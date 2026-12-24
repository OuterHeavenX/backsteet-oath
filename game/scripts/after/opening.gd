extends AfterPart
## THE STORY, third file (see story.gd): the twelve letters, Opening Day, the reply, the roof and the wedding (docs/after_hours/4_story.md).
## Same data, same book: it says so in root(). It keeps in the book:
##   day     1 .. 6 = the step of Opening Day he is in, 7 = it is over. The day is a job: whoever closes the game goes on with his step.
##   hour    the windows Miss Crane has seen, one bit each (and 64: the hour has begun)
##   opened  Line 4 goes to the sea; counts his visits to the diner from then on
##   found, given   twelve bits each, one for every letter (story.gd); l5b = the white bottle is on its way, l11a = Arthur was asked
##   abel, bench    Mr. Abel has answered; Birdie and Arthur eat their sandwiches on the pier
##   reply   1 = her letter is in his bag, 2 = Arthur has it
##   roof, sign, wed, wed_file     asked, how he signed, married, and what the photograph on the wall says
## Every step of the day is a function _step<n>: it loads its room, plays, puts everybody where the next one needs them and counts on.

const Things := preload("res://scripts/act4/date_things.gd")

func root() -> String:
	return "story"

func _story() -> Node:
	return After.parts.get("story")

func _ok(room, r: int = -1) -> bool:
	return valid(room) and (r < 0 or mine(r))

# ---------------------------------------------------------------- what goes on in the rooms
## With the last letter in the bag it is evening on Kettle Street (the picture asks for ah:evening), until he goes on from there without
## it. The calls have their own night.
func leave(_room: Node) -> void:
	if carries(12) and After.job == null:
		book()["evening"] = 1
	else:
		book().erase("evening")

func enter(room: Node) -> void:
	if not has("act4_done") and book().has("day") and not book().has("opened"):
		for k in ["day", "hour", "day_told"]:      # a new story has begun in the middle of that Saturday: it will be Saturday again
			book().erase(k)
	if After.job == self:
		if not _going:
			_day.call_deferred()
		return
	if not has("act4_done") or GameState.quiet_streets():
		return
	_all_eleven()                              # the game was closed while the last of them was read out
	match str(room.room_id):
		"int_records":
			if note_hangs() and _story().due("int_records") != "ah_off10":
				_note_on_the_booth(room)
			elif int(book().get("wed", 0)) > 0:
				_wed_photo(room)
		"oq_kettle":
			if int(book().get("abel", 0)) >= 2:
				_two_on_a_bench(room)
			if carries(12):
				room.offer("letter12", short("odd knock"), short("odd knock"), Vector2(OWN_DOOR.x, 226), func(): _twelve(room), Vector2(34, 40))
		"sx_sea":
			if arthur_sits():
				gone(room, "arthur")
				book()["bench_off"] = int(book().bench_n)      # for one evening: the next time he is back, whether Nico has been up there or not
			elif has("sx_day") and After.parts.arthur.has_method("at_board"):
				After.parts.arthur.at_board(room)
	_somebody_waits(room)

## On the evenings he is up on the pier with Birdie (callers.gd counts them) he cannot stand at his board, unless there is mail for him.
func arthur_sits() -> bool:
	var n := int(book().get("bench_n", 0))
	return n % 2 == 1 and int(book().get("bench_off", 0)) != n and int(book().get("reply", 0)) != 1

func objective() -> String:
	return ""                                  # story.gd reads the list of both

func pause_card() -> Dictionary:
	var left := range(1, 13).filter(func(i): return carries(i))
	if left.is_empty() or After.job != null or not has("act4_done"):      # (in a story told again they wait in the bag)
		return {}
	return {"text": Content.item_name("mailbag") if Content.has_method("item_name") else "First Mail to the Sea", "off": true, "do": Callable(),
		"sub": ", ".join(left.map(func(i): return Content.character_name(str(_letter(i).npc)) if i < 12 else "41 Kettle Street"))}

# ================================================================ THE LETTERS
const OWN_DOOR := Vector2(1030, 230)
const PLACES := {1: 380, 2: 430, 3: 400, 5: 400, 6: 514, 7: 400, 8: 1010, 9: 610, 10: 400, 11: 1010, 12: 1030}

func _letter(no: int) -> Dictionary:
	return own().letters[no - 1]

## It is in the bag, and somebody could have it now.
func carries(no: int) -> bool:
	return _story().letter("found", no) and not _story().letter("given", no)

func due_now(no: int) -> bool:
	return has("act4_done") and carries(no) and GameState.check(str(_letter(no).get("due", "")))

## The service has got a sack up (line.gd), or a letter lay somewhere else.
func letter_found() -> void:
	var no: int = _story().next_letter()
	if no == 0:
		return
	_story().set_letter("found", no)
	if not GameState.has_key("mailbag"):
		GameState.give_key("mailbag")
	_tell(no)

func _tell(no: int) -> void:
	if world != null:
		world.toast(str(After.lamps.lamp("ah_letter_%d" % no).get("hint", "")), UIKit.MUSTARD)

func _address(no: int) -> String:
	var hint_ := str(After.lamps.lamp("ah_letter_%d" % no).get("hint", ""))
	var to := hint_.get_slice("mail for: ", 1) if "mail for: " in hint_ else hint_
	var cut := to.find(". ")
	while cut > 0:                               # up to the end of the first sentence; "Mrs. O." does not end one
		var words := to.left(cut).split(" ")
		if words[-1].length() > 3:
			return to.left(cut)
		cut = to.find(". ", cut + 1)
	return to.trim_suffix(".")

## Where Mrs. Lind is: among the boxes of Brickrow Lane until she has moved to Velvet Street.
func _lind() -> Array:
	return ["up_velvet", 1196] if Quests.state("velvet3") == "done" else ["int_rec", 140]

func _where(no: int) -> Array:
	if no == 4:
		return _lind()
	if no == 5 and int(book().get("l5b", 0)) > 0:
		return ["cm_pier", 200]
	if no == 11 and not GameState.check(str(_letter(11).due)):
		return ["sx_sea", 462] if has("sx_sea_open") else ["sx_landing", 440]
	return [str(_letter(no).room), int(PLACES[no])]

func letter_way(l: Dictionary) -> Dictionary:
	var no := int(str(l.id).trim_prefix("ah_letter_"))
	if not carries(no):
		if no == 12:
			return {"says": short("ah_mail_last")}
		var res: Dictionary = After.parts.line.lamp_way(l)
		if not res.is_empty() and not res.has("says"):      # the line is open, and nobody knows of any mail yet: where it is
			res["says"] = short("ah_mail_more" if int(book().get("canal", 0)) > 0 else "ah_mail_car")
		return res
	if no == 11 and not due_now(11):          # before the first train nobody can be asked: that comes first
		var first: Dictionary = {"text": short("lamp bus"), "do": to_arthur} if has("sx_day") else After.parts.line.lamp_way({"id": "sx_day"})
		first["says"] = short("ah_mail_yet" if has("sx_day") else "ah_mail_day")
		if has("sx_day") and int(book().get("plaque", 0)) == 0:      # the game was closed before they went up: he sits up there, and before that he knows of no plaque
			first["do"] = _by_bus.bind("bw_steps", 585)
		return first
	var to := _where(no)
	var way := {"text": short("lamp bus"), "do": _by_bus.bind(str(to[0]), int(to[1]))}
	if no == 5 and int(book().get("l5b", 0)) > 0:
		way["says"] = short("ah_mail_answer")
	elif no == 4 and to[0] == "int_rec":
		way["says"] = short("ah_mail_lind")
	return way

## Down his stairs, and he is at his board this evening, wherever he ate his sandwich.
func to_arthur() -> void:
	book()["bench_off"] = int(book().get("bench_n", 0))
	_by_bus("sx_sea", 582)

## The driver carries letters for nothing: THE BEARER RIDES FREE. He gets off a few steps before the door.
func _by_bus(id: String, x: int) -> void:
	Audio.sfx("bus_horn")
	world.close_all_menus()
	world.change_room(id, "x:%d" % (x - 120), true)      # whoever does not want to wait for the file stays where he is

## Whoever is not always there is there when there is mail for him.
func _somebody_waits(room: Node) -> void:
	for no in range(1, 12):
		var to := _where(no)
		if to[0] != str(room.room_id) or not due_now(no) or no == 11:
			continue
		var id := "hollis_sister" if no == 5 and int(book().get("l5b", 0)) > 0 else str(_letter(no).npc)
		if room.find_npc(id) == null:
			person(room, id, Vector2(int(to[1]), room.walk_top + 14.0), {"talk": true, "facing": -1})
		var n: NPC = room.find_npc(id)
		if n != null and not n.talkable:             # Mrs. Lind, once she has moved in, only walks up and down: with a letter for her he can talk to her
			n.talkable = true
			n.set_meta("mail_only", true)
		if n != null and not id == "arthur":
			_flag_up(room, n, no)

## A small envelope over the head of whoever there is mail for.
func _flag_up(room: Node, n: NPC, no: int) -> void:
	var e := Envelope.new()
	e.who = n
	e.no = no
	e.part = self
	room.world_node.add_child(e)

class Envelope extends Node2D:
	var who: NPC
	var no := 1
	var part: Node
	var _t := 0.0
	func _process(d: float) -> void:
		_t += d
		if not is_instance_valid(who) or not part.carries(no):
			queue_free()
			return
		position = who.position + Vector2(0, 0.5)
		visible = who.visible and who.room != null and not who.room.cutscene
		queue_redraw()
	func _draw() -> void:
		var tex := SpriteLib.icon("letter_%d" % no)
		if tex != null:
			draw_texture_rect(tex, Rect2(-13, -float(who.height) - 26.0 + sin(_t * 2.6) * 1.8, 26, 17), false)

func _mail(room, npc: NPC, no: int, second: String = "_b") -> bool:
	if room.room_id != _where(no)[0] or not due_now(no) or not _story().quiet(room):
		return false
	_story().set_letter("given", no)
	if no != 5:
		GameState.set_flag("ah_letter_%d" % no)
	if no == 4:
		book()["abel"] = maxi(int(book().get("abel", 0)), 1)
	elif no == 5:                              # it is delivered when the answer is
		_story().book()["given"] = int(book().get("given", 0)) & ~16
		book()["l5b"] = 1
		GameState.give_key("white_bottle")
	save()
	if npc.has_meta("mail_only"):
		npc.talkable = false
	await _read_out(room, npc, no, second)
	_all_eleven()
	return true

func _read_out(room, npc: NPC, no: int, second: String) -> void:
	var p: Player = room.player
	var side := 1 if p.position.x > npc.position.x else -1
	_story()._open(room, npc.position.x + 24.0 * side)
	p.position = Vector2(npc.position.x + 44.0 * side, maxf(p.position.y, room.walk_top + 8.0))
	face(p, -side)
	face(npc, side)
	pose(p, "offer")
	var price: NPC = null
	if no == 1 and room.find_npc("price") == null:
		price = person(room, "price", Vector2(npc.position.x - 52.0 * side, room.walk_top + 14.0), {"facing": side})
	var sits: NPC = room.find_npc("price") if no == 1 else null          # on her stool, across the counter from her
	if sits != null:
		sits.position = Vector2(380 - 46 * side, 269)      # the two red ones stand at 330 and 430, and are 21 high
		face(sits, side)
		pose(sits, "sit")
	var on: bool = await _story()._talk(room, "ah_l%d_a" % no)
	pose(p, "")
	if on:
		await show_letter(no)
	if on and valid(room):
		await _story()._talk(room, "ah_l%d%s" % [no, second])
	if no == 6 and on and valid(room):          # somewhere below the walk something large turns over
		Audio.sfx("splash", 2.0, 0.0, 0.6)
	if price != null and is_instance_valid(price) and valid(room):
		room.remove_npc(price)
	elif sits != null and valid(room):
		_story()._go(room, sits, sits.home, 90.0)
	close(room)

func show_letter(no: int) -> void:
	var l: Dictionary = _letter(no).duplicate()
	l["to"] = _address(no)
	await LetterCard.read(l)

## With the eleventh letter delivered the bag is not empty.
func _all_eleven() -> void:
	if int(book().get("given", 0)) & 2047 == 2047 and not _story().letter("found", 12):
		_story().set_letter("found", 12)
		_tell(12)

func talk_dot(room, npc) -> bool:
	return await _mail(room, npc, 1)

func talk_otis(room, npc) -> bool:
	return await _mail(room, npc, 2, "_b_open" if has("sx_day") else "_b")

func talk_benny(room, npc) -> bool:
	return await _mail(room, npc, 3)

func talk_lind(room, npc) -> bool:
	return await _mail(room, npc, 4)

func talk_rosa(room, npc) -> bool:
	return int(book().get("l5b", 0)) == 0 and await _mail(room, npc, 5)

func talk_sal(room, npc) -> bool:
	return await _mail(room, npc, 6)

func talk_hank(room, npc) -> bool:
	return await _mail(room, npc, 7)

func talk_odette(room, npc) -> bool:
	return await _mail(room, npc, 8)

func talk_strand_ed(room, npc) -> bool:
	return await _mail(room, npc, 9)

func talk_gus(room, npc) -> bool:
	return await _mail(room, npc, 10)

## Forty-nine years with a headache: she gets the answer herself.
func talk_hollis_sister(room, npc) -> bool:
	if not has("act4_done") or room.room_id != "cm_pier" or int(book().get("l5b", 0)) != 1 or not carries(5) or not _story().quiet(room):
		return false
	_story().set_letter("given", 5)
	GameState.set_flag("ah_letter_5")
	GameState.take_key("white_bottle")
	save()
	_story()._open(room, npc.position.x + 20.0)
	room.player.position = npc.position + Vector2(44, 4)
	face(room.player, -1)
	face(npc, 1)
	pose(room.player, "offer")
	await say(room, "ah_l5_c")
	if valid(room):
		pose(room.player, "")
	close(room)
	_all_eleven()
	return true

func talk_birdie(room, npc) -> bool:
	if not has("act4_done") or room.room_id != "bw_carousel" or not carries(11) or not _story().quiet(room):
		return false
	if not due_now(11):
		if room.get_meta("not_yet", false):
			return false
		room.set_meta("not_yet", true)
		world.toast("NOT YET. In pencil. Somebody ought to be asked.", UIKit.MUSTARD)
		return true
	_story().set_letter("given", 11)
	GameState.set_flag("ah_letter_11")
	book()["bench"] = 1
	save()
	await _read_out(room, npc, 11, "_b")
	if valid(room):                            # she puts her barrel into his arms and runs
		_story()._open(room, npc.position.x)
		var barrel = _story()._bit(room, room.player.position, func(n): OddThings.prop_picture(n, "barrel", n.at_hand() + Vector2(0, 2)), {"on": room.player})
		pose(room.player, "carry")
		Audio.sfx("crate_fall", -6.0)
		await _story()._go(room, npc, Vector2(npc.position.x + 230.0, npc.position.y), 175.0, "run")
		if valid(room):
			room.remove_npc(npc)
			await voice(room, room.player.position + Vector2(120, -70), str(Content.bubbles.ah_l11_out[0][1]))
		if valid(room):
			barrel.queue_free()
			pose(room.player, "")
		close(room)
	_all_eleven()
	return true

## Before anything else that somebody has to say (after.gd, talk_first): whoever stands before them with a letter for them gives it to
## them, and when the shop is swept Tess wants to know whether it is Saturday. Nobody reads a letter while there is a fight in the street:
## he is told so, or he would press and press.
func comes_first(room, npc: NPC) -> bool:
	if not valid(room) or not has("act4_done"):
		return false
	if not _story().quiet(room):
		if room.combat_active() and _mail_for(room, npc):
			world.toast(short("ah_mail_wait"), UIKit.CREAM)
		return false
	match npc.npc_id:
		"tess":
			return _is_it_saturday(room)
		"arthur":
			return room.room_id == "sx_sea" and has("sx_day") and (int(book().get("reply", 0)) == 1 or _may_ask_him())
		"hollis_sister":
			return room.room_id == "cm_pier" and int(book().get("l5b", 0)) == 1 and carries(5)
	return _mail_for(room, npc)

func _mail_for(room, npc: NPC) -> bool:
	for no in range(1, 12):
		if str(_letter(no).npc) == npc.npc_id and room.room_id == str(_where(no)[0]) and due_now(no) and (no != 5 or int(book().get("l5b", 0)) == 0):
			return true
	return false

func _is_it_saturday(room) -> bool:
	return GameState.check("act4_done & ah:asked & !ah:day") and room.room_id in ["int_records", "oq_roof"] and not room.get_meta("ah_not_yet", false)

func _may_ask_him() -> bool:
	return carries(11) and not book().has("l11a") and int(book().get("plaque", 0)) > 0

func talk_arthur(room, npc) -> bool:
	if After.job == self:
		return true
	if room.room_id != "sx_sea" or not _story().quiet(room):
		return false
	if _may_ask_him():
		book()["l11a"] = 1
		save()
		await _with_arthur(room, npc, "ah_l11_ask")
		close(room)
		return true
	if int(book().get("reply", 0)) != 1 or not has("sx_day"):
		return false
	book()["reply"] = 2
	save()
	if await _with_arthur(room, npc, "ah_reply2_1"):
		await LetterCard.read({"text": str(own().reply.text), "reply": true})
		if valid(room):
			pose(npc, "look_down")
			await _story()._talk(room, "ah_reply2_2", {2: func(): pose(npc, "")})
	if valid(room):
		pose(npc, "")
		room.vis.show_state("both_ways", true)
	close(room)
	return true

func _with_arthur(room, npc, id: String) -> bool:
	_story()._open(room, npc.position.x + 22.0)
	room.player.position = npc.position + Vector2(46, 6)
	face(room.player, -1)
	face(npc, 1)
	return await _story()._talk(room, id)

# ---------------------------------------------------------------- half past four
## Mrs. Lind has read her letter: she stands under No. 8 and does not go away.
func ah_abel(room) -> void:
	book()["abel"] = 2
	save()
	_story()._open(room, 236.0, 1.5)
	var she := person(room, "lind", Vector2(250, 236), {"facing": -1})
	pose(she, "look_up")
	if await _story()._rest(room, 0.9):
		await bubble(room, she, str(Content.bubbles.ah_abel[0][1]))
	if valid(room):
		Audio.sfx("wood_knock", -8.0)
		await voice(room, ABEL_WINDOW, str(Content.bubbles.ah_abel[1][1]))
	await _story()._rest(room, 0.8)
	if valid(room):
		gone(room, "lind")
		_two_on_a_bench(room)
	close(room)

const ABEL_WINDOW := Vector2(230, 116)

func _two_on_a_bench(room) -> void:
	for row in [["abel", 1258, 1], ["lind", 1284, -1]]:
		if room.find_npc(row[0]) == null:
			person(room, row[0], Vector2(row[1], 232), {"sprite": DayGuest.sheet_of(row[0]), "talk": true, "facing": row[2], "pose": "sit"})

# ---------------------------------------------------------------- the twelfth
func _twelve(room) -> void:
	if not _story().quiet(room) or not carries(12):
		return
	room.withdraw("letter12")
	flag("tess_out")                           # nobody works behind the pane while she stands at the door or goes upstairs (west.gd takes it back)
	room.vis.refresh_state()
	_story().set_letter("given", 12)
	GameState.set_flag("ah_letter_12")
	room.vis.show_state("window_open", false, true)      # (the picture would have it open from this moment on)
	save()
	var p: Player = room.player
	_story()._open(room, OWN_DOOR.x - 6.0, 1.5, 190.0)
	p.position = OWN_DOOR + Vector2(-34, 6)
	face(p, 1)
	Audio.sfx("knock")
	await _story()._rest(room, 0.9)
	if not valid(room):
		return
	Audio.sfx("door_bell", -8.0)
	var t: NPC = _story()._tess(room, OWN_DOOR + Vector2(4, 2), -1)
	pose(t, "headphones")
	var on: bool = await _story()._talk(room, "ah_l12_a")
	pose(t, "")
	if on:
		await show_letter(12)
	if on and valid(room):
		var id := "ah_l12_b_open" if has("sx_day") else "ah_l12_b"
		on = await _story()._talk(room, id, {3: func(): pose(t, "look_up")})
		pose(t, "")
	if on:
		await _story()._rest(room, 1.2)
	if not valid(room):
		return
	gone(room, "tess")
	Audio.sfx("door_bell", -10.0)
	if on:
		await _story()._rest(room, 1.6)
	if valid(room):
		Audio.sfx("gate_squeal", -16.0, 0.0, 1.7)      # a sash that has not been pushed up since spring
		Audio.sfx("wood_knock", -2.0)
		_window_lamp(room, false)
		var low: bool = room.world.playfield_visible_h() < 330.0      # a phone has to step back: else her words hang before the window
		room.focus_camera(WINDOW.x, 1.0 if low else 1.5, 130.0 if low else 140.0)
		if on:
			await voice(room, WINDOW + Vector2(0, -14), str(Content.bubbles.ah_l12_up[0][1]))
			Audio.sfx("gulls", -8.0)
			await _story()._rest(room, 1.6)
	if valid(room):
		_window_lamp(room)
		Audio.sfx("lamp_on", -6.0)
		if on:
			await voice(room, WINDOW + Vector2(0, -14), str(Content.bubbles.ah_l12_lamp[0][1]))
	close(room)

const WINDOW := Vector2(994.5, 84)
## The window in its picture (state_window_open, three pixels a unit): all of it, the upper glass, the opening with the lamp and the curtain.
const PANES := [[Color(0.80, 0.70, 0.74), [[65, 54], [120, 54], [120, 141], [128, 142], [128, 154], [56, 154], [54, 149], [66, 106]]],
	[Color(0.34, 0.27, 0.50), [[69, 56], [96, 56], [96, 72], [69, 72]]], [Color(0.34, 0.27, 0.50), [[69, 78], [115, 78], [115, 84], [69, 84]]],
	[Color(0.40, 0.32, 0.56), [[69, 90], [115, 90], [115, 137], [104, 139], [104, 145], [89, 145], [89, 137], [74, 137], [58, 148], [55, 146], [68, 112]]]]

## The window over the shop stands open, and a lamp is on the sill: Miss Crane can find it from the sea. (The picture of the street has
## both from the letter on; before that the sash goes up on a dark room.)
func _window_lamp(room, on: bool = true) -> void:
	for c in room.world_node.get_children():
		if c.has_meta("window_lamp"):
			c.free()
	room.vis.show_state("window_open", on, true)
	if on:
		return
	# the same picture before anybody has pressed the switch: the frame and the sill in the light of the street, the room behind them dark
	var tex: Texture2D = load("res://assets/bg2/oq_kettle/state_window_open.webp")
	var b = _story()._bit(room, Vector2(WINDOW.x, 200), func(n):
		for part in PANES:
			var pts := PackedVector2Array()
			var uvs := PackedVector2Array()
			for q in part[1]:
				pts.append(Vector2(964.333 - WINDOW.x, 48.333 - 200.0) + Vector2(q[0], q[1]) / 3.0)
				uvs.append(Vector2(q[0], q[1]) / tex.get_size())
			n.draw_colored_polygon(pts, part[0], uvs, tex), {"stay": true})
	b.modulate = Color.WHITE
	b.set_meta("window_lamp", true)

# ================================================================ OPENING DAY
const LAST := 6
const ASKED := {"oq_kettle": "evening", "sx_sea": ""}         # the pictures the day wants, whatever the story says
const PLATFORM := [1174.0, 466.0, 1696.0]                    # where Number 9 stands by the sea, and where the tunnels cut her off
const SUNS := {520: 7, 680: 6, 840: 5, 1000: 4, 1160: 3, 1414: 2}
## The windows of the hour: where, which lines, and which others when a letter was delivered.
const VIEWS := [[520, "ah_win1"], [1000, "ah_win2"], [840, "ah_win3"], [680, "ah_win4", "ah_letter_6", "ah_win4_sal"], [1160, "ah_win5", "ah_letter_10", "ah_win5_gus"],
	[1414, "ah_win6"]]
## Who comes, where he stands during the hour, how he looks, which way, and what has to have happened first.
const GUESTS := [["dot", 1548, 238, "stand", -1, ""], ["mara", 922, 236, "stand", 1, ""], ["eli", 760, 238, "stand", 1, ""], ["pip", 1034, 236, "look_up", -1, ""],
	["birdie", 1108, 240, "stand", 1, ""], ["hank", 1500, 240, "stand", 1, ""], ["benny", 610, 240, "stand", -1, ""], ["otis", 1206, 234, "stand", 1, ""],
	["inspector", 1626, 240, "attention", -1, ""], ["abel", 1352, 236, "stand", 1, "ah:abel>=2"], ["lind", 1376, 238, "stand", -1, "ah:abel>=2"],
	["hollis_sister", 566, 238, "stand", -1, "ah_letter_5"], ["strand_ed", 1460, 242, "stand", -1, "ah_letter_9"], ["sal", 706, 240, "stand", -1, "ah_letter_6"],
	["gus", 1184, 240, "stand", -1, "ah_letter_10"]]
const HOUR := 57                                             # minutes, and every window takes nine of them
const OWN_TIME := 4 * 60 * 60                                # ticks until the clock no longer waits for them

var _going := false
var _skipped := false
var _skipper: Node = null
var _guests := {}
var _heights := {}
var nine: TrainNine = null

func talk_tess(room, _npc) -> bool:
	if After.job != null or not _is_it_saturday(room) or not _story().quiet(room):
		return false
	if not book().has("day_told"):
		book()["day_told"] = 1
		world.toast("Opening Day takes about ten minutes. Everybody will be there.", UIKit.MUSTARD)
	if await ask(room, "ah_day", ["It's Saturday.", "Not yet."]) != 0:
		if valid(room):
			room.set_meta("ah_not_yet", true)
		return true
	if valid(room):
		saturday.call_deferred()
	return true

func saturday() -> void:
	if not After.start(self):
		return
	if valid(world.room):
		world.room.player.drop_weapon()        # nobody fetches a lady with a lead pipe in his hand: it stays in the shop
	book()["day"] = 1
	book().erase("hour")
	RoomVisuals.asked = ASKED.duplicate()
	_day()

func resumes(_room_id: String) -> bool:
	if int(book().get("day", 0)) < 1 or book().has("opened") or not has("act4_done"):
		return false
	RoomVisuals.asked = ASKED.duplicate()
	_going = false
	return true

func saves_here() -> bool:
	return true                                  # wherever he is: the step begins again

func plays() -> String:
	return "none" if int(book().get("day", 0)) in [2, 5, 6] else ""

func dropped() -> void:
	_going = false
	_unwatch()
	DayGuest.forget()

func dress(room: Node) -> void:
	room.lock_exits(true, "")

func _day() -> void:
	if _going or After.job != self:
		return
	_going = true
	var r := run
	while mine(r) and not book().has("opened"):
		var n := clampi(int(book().day), 1, LAST)
		await call("_step%d" % n, r)
		if mine(r) and int(book().day) == n and not book().has("opened"):
			push_warning("Opening Day stands still in step %d" % n)
			break
	if r != run:
		return
	_going = false
	_unwatch()
	DayGuest.forget()
	Story.busy = false
	After.over(self)
	if world != null and valid(world.room):
		world.room.lock_exits(false, "")
		world.autosave()

## The room of a step, still black, everybody out of it who does not belong to the day; null = the day is over.
func _to(id: String, x: int, r: int) -> Node:
	_unwatch()
	_guests.clear()
	_heights.clear()
	nine = null
	var room: Node = await go(id, "x:%d" % x)
	if not _ok(room, r):
		return null
	Story.busy = true
	room.set_cutscene(true)
	room.player.set_calm({})
	return room

func _next(n: int) -> void:
	book()["day"] = n
	_unwatch()

## SKIP for the stretches in which nobody speaks.
func _watch(room) -> void:
	_unwatch()
	_skipper = Things.Skipper.new()
	_skipper.quiet = true
	_skipper.room = room
	_skipper.pressed.connect(func(): _skipped = true)
	add_child(_skipper)

func _unwatch() -> void:
	_skipped = false
	if is_instance_valid(_skipper):
		_skipper.queue_free()
	_skipper = null

## Calls `each` with 0, 1, 2 .. until `last`, one a tick; SKIP ends it. False = the day is over.
func _ticks(room, r: int, last: int, each: Callable = Callable()) -> bool:
	var t := 0
	while _ok(room, r) and t <= last and not _skipped:
		if not get_tree().paused:
			if each.is_valid():
				each.call(t)
			t += 1
		await get_tree().physics_frame
	return _ok(room, r)

func _beat(room, r: int, secs: float) -> bool:
	return await _ticks(room, r, int(secs * 60.0))

## One word on the button, and it goes on by itself after some seconds.
func _press(room, r: int, word: String, secs: float = 7.0) -> bool:
	var p: Player = room.player
	var pressed := [false]
	room.set_cutscene(false)
	Story.busy = true
	p.set_calm({"speed": 0.0, "pose": p.scripted_anim, "keys": ["punch", "kick", "jump", "guard"], "drop": false})
	var t := 0
	while _ok(room, r) and not pressed[0] and not _skipped and t < secs * 60.0:
		if not get_tree().paused:
			t += 1
			if t < 12:
				p.buf.clear()
			elif room.offers.is_empty():
				room.offer("press", word, word, p, func(): pressed[0] = true, Vector2(9999, 9999))
			for a in ["punch", "kick", "jump", "guard"]:
				if t >= 12 and p.consume(a):
					pressed[0] = true
		await get_tree().physics_frame
	if valid(room):
		room.withdraw("press")
		p.set_calm({})
		room.set_cutscene(true)
	return _ok(room, r)

func _coming() -> Array:
	return GUESTS.filter(func(g): return GameState.check(str(g[5])))

## Everybody of Opening Day who is somebody else than the six who act: painted figures, see day_guest.gd.
func _guest(room, id: String, at: Vector2, look: int = 1, how: String = "stand") -> DayGuest:
	if is_instance_valid(_guests.get(id)):
		_guests[id].stay(at, look, how)
	else:
		_guests[id] = DayGuest.put(room, id, at, look, how)
	return _guests[id]

# ---------------------------------------------------------------- arm in arm
## Nico and Miss Crane in one picture (pair_nico_georgina). She holds on to him, he sets the pace.
func _arm(room, at: Vector2) -> Couple:
	room.set_cutscene(false)
	Story.busy = true
	room.player.set_calm({"speed": 0.0, "drop": false})
	room.player.position = at + Vector2(6, 0)
	figure(room, "georgina").position = at - Vector2(6, 0)
	face(room.player, 1)
	var c: Couple = room.pair_start("nico", "georgina", "stand", at)
	return c

## While the two are one picture nobody else reads the stick.
func _stick() -> Vector2:
	return Vector2.ZERO if world.dialogue_active() or world.top_menu() != null else Input.get_vector("move_left", "move_right", "move_up", "move_down")

func _stroll(room, c: Couple, step: Vector2) -> void:
	var how := "walk" if step.length() > 0.05 else "stand"
	if absf(step.x) > 0.05 and (step.x > 0.0) == c.one_left:      # he is on the side they are going to
		c.turn()
	if c.scripted_anim != how:
		c.show_pose(how)
	c.position += step

## Along the street with somebody on his arm. The stick to the right, or nothing at all: after a moment she leads on herself. The stick to
## the left: they stand and look at it.
func _along(room, r: int, to: float, speed: float, each: Callable) -> bool:
	var c: Couple = room.couple
	var idle := 0.0
	while _ok(room, r) and is_instance_valid(c) and c.position.x < to and not _skipped:
		if not get_tree().paused:
			var s := _stick().x
			idle = 0.0 if absf(s) > 0.2 else idle + 1.0 / 60.0
			var on := s > 0.2 or idle > 2.0
			_stroll(room, c, Vector2(speed / 60.0 if on else 0.0, 0.0))
			each.call(c.position.x)
		await get_tree().physics_frame
	if _ok(room, r) and is_instance_valid(c):
		c.position.x = to
		c.show_pose("stand")
	return _ok(room, r)

# ---------------------------------------------------------------- 1: the 4:45
func _step1(r: int) -> void:
	var room = await _to("oq_kettle", 150, r)
	if room == null:
		return
	await DayGuest.prepare(["dot", "pip", "alvarez", "duke"])
	if not _ok(room, r):
		return
	var p: Player = room.player
	p.position = Vector2(150, 246)
	face(p, 1)
	for id in ["pip", "alvarez", "dot", "duke"]:
		gone(room, id)
	_guest(room, "dot", Vector2(462, 224), -1)
	_guest(room, "pip", Vector2(700, 226), -1)
	_guest(room, "alvarez", Vector2(836, 232), -1)
	_guest(room, "duke", Vector2(908, 232), -1)
	room.focus_camera(236, 1.25, 200.0)
	var bus = load(Story.KETTLE_THINGS).Bus.new()
	bus.visible = false
	room.world_node.add_child(bus)
	bus.approach(room, BUS_AT)
	bus.visible = true
	_watch(room)
	card("SATURDAY")
	await dark(false, 0.9)
	await _beat(room, r, 1.2)
	if not _ok(room, r):
		return
	bus.roll_in()
	await until(room, func(): return bus.stands or _skipped, 9.0)
	if not _ok(room, r):
		return
	bus.open_door(true)
	await _beat(room, r, 0.9)
	if not _ok(room, r):
		return
	var price := person(room, "price", Vector2(BUS_AT - 92.0, 250), {"facing": -1})
	var she := person(room, "georgina", Vector2(BUS_AT - 86.0, 248), {"sprite": "georgina_coat", "facing": -1})
	she.visible = false
	if not _skipped:
		await walk(room, price, Vector2(212, 238), 70.0)
	if not _ok(room, r):
		return
	face(price, 1)
	await _beat(room, r, 0.6)
	if not _ok(room, r):
		return
	she.visible = true
	if not _skipped:
		await walk(room, she, Vector2(186, 250), 42.0)
	if not _ok(room, r):
		return
	price.position = Vector2(214, 238)
	she.position = Vector2(186, 250)
	face(she, -1)
	face(price, -1)
	bus.pull_away()
	await _story()._talk(room, "ah_open1")
	if not _ok(room, r):
		return
	_skipped = false
	await _press(room, r, short("odd arm"))
	if not _ok(room, r):
		return
	_arm(room, Vector2(170, 246))
	price.position = Vector2(118, 240)
	var said := {}
	room.release_camera()
	await _along(room, r, 990.0, 52.0, func(x: float):
		_behind(price, x - 62.0, 240.0)
		_on_the_way(room, x, said))
	if not _ok(room, r):
		return
	_guests.duke.stay(Vector2(908, 232), 1)
	_let_go(room, Vector2(1000, 244), Vector2(976, 240))
	face(she, 1)
	price.position = Vector2(928, 240)
	face(price, 1)
	pose(price, "")
	if not _skipped:
		room.focus_camera(1010, 1.35, 196.0)
		pose(she, "look_up")
		await _beat(room, r, 1.8)
		if not _ok(room, r):
			return
		pose(she, "")
		await walk(room, she, Vector2(1016, 236), 34.0)
		await _beat(room, r, 1.0)
	if _ok(room, r):
		_next(2)

const BUS_AT := 330.0

func _behind(who: Actor, x: float, y: float) -> void:
	var before := who.position.x
	who.position = Vector2(maxf(x, before) if x > before else before, y)
	face(who, 1)
	pose(who, "walk" if who.position.x - before > 0.05 else "")

func _on_the_way(room, x: float, said: Dictionary) -> void:
	for row in [[214.0, "abel"], [400.0, "dot"], [640.0, "pip"], [776.0, "alvarez"], [858.0, "duke"]]:
		if x < row[0] or said.has(row[1]):
			continue
		said[row[1]] = true
		match str(row[1]):
			"abel":
				var text := str(Content.bubbles.ah_walk1[0][1])
				room.call_from(ABEL_WINDOW, text, reading(text))
			"dot":
				_guests.dot.plates = 4
				_guests.dot.say("ah_walk2", 0, 2.4)
				var dot: DayGuest = _guests.dot        # .. and off she goes; the words hang where she said them
				get_tree().create_timer(2.3, false).timeout.connect(func():
					if is_instance_valid(dot):
						dot.go(Vector2(1010, 226), 132.0))
			"pip":
				_guests.pip.say("ah_walk3")
			"alvarez":
				_guests.alvarez.say("ah_walk4")
				Audio.sfx("dog_bark", -8.0)
			"duke":
				_guests.duke.pose = "cap_off"

func _let_go(room, he: Vector2, she: Vector2) -> void:
	room.set_cutscene(true)
	room.pair_end(true)
	room.player.set_calm({})
	room.player.position = he
	var g := figure(room, "georgina")
	if g != null:
		g.position = she
		g.visible = true
	room.player.visible = true

# ---------------------------------------------------------------- 2: it's a shop
func _step2(r: int) -> void:
	var room = await _to("int_records", 90, r)
	if room == null:
		return
	var p: Player = room.player
	p.position = Vector2(66, 272)
	face(p, 1)
	var t: NPC = _story()._tess(room, _story().COUNTER, -1)
	t.mode = "behind_counter"
	t.rest_pose = "lean_on"
	var she := person(room, "georgina", Vector2(98, 256), {"sprite": "georgina_coat", "facing": 1})
	var price := person(room, "price", Vector2(40, 262), {"facing": 1})
	room.focus_camera(236, 1.3, 206.0)
	var lid := _shut_lid(room)
	_watch(room)
	await dark(false, 0.8)
	await _beat(room, r, 1.0)
	if not _ok(room, r):
		return
	await _story()._talk(room, "ah_open2_1")
	if not _ok(room, r):
		return
	_skipped = false
	# the whole room, nine seconds, and she touches nothing
	pose(she, "walk")
	await _ticks(room, r, 540, func(i: int):
		var k := i / 540.0
		she.position = Vector2(98, 256).lerp(Vector2(552, 238), k)
		pose(she, "look_up" if (i > 190 and i < 260) or (i > 390 and i < 440) else "walk")
		face(t, -1 if she.position.x < t.position.x else 1)
		room.focus_camera(lerpf(236.0, 500.0, k), 1.3, 206.0)
		if i == 120:
			p.scripted_anim = "walk"
		if i > 120 and i < 420:
			p.position = Vector2(66, 272).lerp(Vector2(300, 276), (i - 120) / 300.0)
		if i == 420:
			p.scripted_anim = "")
	if not _ok(room, r):
		return
	p.scripted_anim = ""
	p.position = Vector2(300, 276)
	she.position = Vector2(552, 238)
	face(she, 1)
	face(t, 1)
	pose(she, "hand_up")
	price.position = Vector2(200, 262)
	room.focus_camera(480, 1.4, 202.0)
	await _beat(room, r, 1.0)
	if not _ok(room, r):
		return
	_skipped = false
	var on: bool = await _story()._talk(room, "ah_open2_2", {2: func(): pose(she, "look_up")})
	if on:
		if has("ah_letter_12"):
			on = await _story()._talk(room, "ah_open2_letter", {1: func(): face(she, -1)})
		else:
			on = await _story()._talk(room, "ah_open2_plain", {1: func(): face(she, -1), 2: func(): pose(t, "look_up")})
	if not _ok(room, r):
		return
	pose(she, "")
	pose(t, "")
	t.mode = "idle"
	t.rest_pose = ""
	if on:
		# Tess opens the lid herself, and Miss Crane goes first
		await _story()._go(room, t, Vector2(412, 262), 80.0)
		if _ok(room, r):
			face(t, 1)
			pose(t, "pickup")
			Audio.sfx("creak")
			lid.call()
			await _story()._go(room, she, Vector2(452, 258), 62.0)
			await _story()._rest(room, 0.4)
	if _ok(room, r):
		_next(3)

## She has swept behind the counter: the hatch is shut again, and the suitcase stands on it. What comes back opens it.
func _shut_lid(room) -> Callable:
	var c: Node = After.parts.callers
	var up := [0]
	room.vis.show_state("hatch", false, true)
	_story()._bit(room, c.LID + Vector2(0, -8), func(n): c._lid(n, up[0]), {"live": true})
	var case_: Node2D = _story()._bit(room, c.LID + Vector2(0, -7), c._suitcase)
	return func():
		case_.create_tween().tween_property(case_, "position:x", c.LID.x + 30.0, 0.4)
		up[0] = 1
		if await wait(room, 0.3):
			up[0] = 2

# ---------------------------------------------------------------- 3: all aboard
func _step3(r: int) -> void:
	var room = await _to("sx_kettle", 240, r)
	if room == null:
		return
	await DayGuest.prepare(_coming().map(func(g): return g[0]) + ["boggs"])
	if not _ok(room, r):
		return
	var p: Player = room.player
	p.position = Vector2(296, 244)
	var she := person(room, "georgina", Vector2(330, 240), {"sprite": "georgina_coat", "facing": 1})
	var t := person(room, "tess", Vector2(256, 250), {"facing": 1})
	var price := person(room, "price", Vector2(222, 240), {"facing": 1})
	var crisp := person(room, "crisp", Vector2(486, 238), {"facing": -1})
	pose(crisp, "attention")
	for a in [p, t, price]:
		face(a, 1)
	room.vis.show_state("lit", true)
	_guest(room, "boggs", Vector2(570, 240), -1, "attention")
	var at := 640.0
	for g in _coming():
		if g[0] != "otis":
			_guest(room, g[0], Vector2(at, 238.0 + int(at) % 3 * 5.0), -1)
			at += 27.0
	_guests.dot.plates = 4
	nine = TrainNine.put(room, 1230.0, 430.0, 1204.0)
	nine.garland = true
	nine.glow = 0.5
	_ride(_guest(room, "otis", Vector2(1204, 190), -1), TrainNine.WINDOWS[0] - 8.0, "drive")
	room.focus_camera(560, 1.0)
	_watch(room)
	await dark(false, 0.8)
	Audio.sfx("train_horn", -10.0, 0.0)
	await _beat(room, r, 1.4)
	if not _ok(room, r):
		return
	if not _skipped:
		Audio.sfx("car_pass", -4.0, 0.0, 0.8)
		nine.go(1230.0, 454.0, 5.0)
		await _beat(room, r, 5.1)
	if not _ok(room, r):
		return
	nine.x = 454.0
	Audio.sfx("car_jerk", -8.0)
	nine.open(true)
	if not _skipped:
		for i in 2:
			_guests.otis.pose = ["wave", "drive"][i]
			_guests.otis.say("ah_open3_otis", i)
			await _beat(room, r, 2.6)
			if not _ok(room, r):
				return
		await walk(room, she, Vector2(454, 240), 62.0)
	if not _ok(room, r):
		return
	_skipped = false
	she.position = Vector2(454, 240)
	p.position = Vector2(426, 248)
	t.position = Vector2(398, 246)
	price.position = Vector2(366, 240)
	for a in [p, t, price, she]:
		face(a, 1)
	room.focus_camera(480, 1.5, 204.0)
	await _beat(room, r, 0.5)
	if not _ok(room, r):
		return
	var ticket = _story()._bit(room, she.position, func(n): _story()._icon(n, "ticket1", n.at_hand() + Vector2(3, 5), 11.0), {"on": she})
	await _story()._talk(room, "ah_open3", {
		1: func(): pose(crisp, "glove"),            # he takes his gloves off to hold it
		2: func():
			pose(crisp, "clip")
			Audio.sfx("ticket_punch", 2.0, 0.0),
		3: func():
			if is_instance_valid(ticket):
				ticket.queue_free()
			pose(crisp, "attention"),
		5: func(): _guests.boggs.pose = "salute",
		6: func(): _guests.boggs.pose = "stand"})
	if not _ok(room, r):
		return
	if is_instance_valid(ticket):
		ticket.queue_free()
	pose(crisp, "cap_off")
	room.focus_camera(560, 1.0)
	if not _skipped:
		# and everybody gets on
		var row: Array = _coming().map(func(g): return g[0]).filter(func(id): return id != "otis")
		var i := 0
		for id in row:
			_gets_on(_guests[id], 100.0 + 22.0 * (i % 15), i * 14, r)
			i += 1
		await walk(room, she, Vector2(516, 226), 60.0)
		if _ok(room, r):
			await _press(room, r, short("odd arm"), 5.0)
		if _ok(room, r):
			_ride(she, TrainNine.WINDOWS[1], "sit_back")
			_ride(price, TrainNine.WINDOWS[2] + 18.0)
			await walk(room, p, Vector2(520, 222), 90.0)
		if _ok(room, r):
			_ride(p, TrainNine.WINDOWS[1] + 24.0)
			await walk(room, t, Vector2(520, 222), 100.0)
		if _ok(room, r):
			_ride(t, TrainNine.WINDOWS[2] - 14.0)
			await until(room, func(): return row.all(func(id): return _guests[id].lifted) or _skipped, 9.0)
		if _ok(room, r):
			nine.open(false)
			Audio.sfx("train_horn", -4.0, 0.0)
			await _beat(room, r, 1.0)
			if _ok(room, r):
				nine.pull_out()
				await _beat(room, r, 3.4)
	if _ok(room, r):
		_next(4)

func _ride(who: Node2D, dx: float, how: String = "stand", look: int = -1) -> void:
	if not is_instance_valid(nine):
		return
	if who is DayGuest:
		who.stay(who.position, look, how)
		who.lifted = true
	nine.board(who, dx, how, look)

func _gets_on(g: DayGuest, dx: float, wait_ticks: int, r: int) -> void:
	for i in wait_ticks:
		await get_tree().physics_frame
	if not mine(r) or not is_instance_valid(g) or not is_instance_valid(nine):
		return
	if await g.go(Vector2(nine.x + TrainNine.DOOR, 220), 105.0) and mine(r):
		_ride(g, dx, "stand", -1 if int(dx) % 2 == 0 else 1)

# ---------------------------------------------------------------- 4: I'm on a TRAIN
const BENCH_Y := 220.0                                       # whoever sits on the long bench of Number 9 has his feet here

func _step4(r: int) -> void:
	var room = await _to("ul_train", 1090, r)
	if room == null:
		return
	await DayGuest.prepare(_coming().map(func(g): return g[0]))
	if not _ok(room, r):
		return
	var p: Player = room.player
	room.set_arena(968.0, 1432.0)
	p.position = Vector2(1062, 262)
	face(p, 1)
	var she := person(room, "georgina", Vector2(1112, BENCH_Y), {"sprite": "georgina_coat", "facing": 1})
	pose(she, "sit")
	person(room, "price", Vector2(1008, 250), {"facing": 1})
	var t := person(room, "tess", Vector2(1192, 252), {"facing": -1})
	pose(t, "headphones")
	var places := [["dot", 1228, BENCH_Y, "sit"], ["pip", 1148, 240, "look_up"], ["mara", 1262, 252, "stand"], ["eli", 1288, 254, "stand"], ["benny", 1318, 248, "stand"],
		["birdie", 1348, 256, "stand"], ["hank", 1376, 248, "stand"], ["otis", 1412, 246, "stand"], ["abel", 1086, BENCH_Y, "sit"], ["lind", 1064, BENCH_Y, "sit"]]
	for g in places:
		if _coming().any(func(x): return x[0] == g[0]):
			_guest(room, g[0], Vector2(g[1], g[2]), -1, g[3])
	_guests.dot.plates = 4
	_watch(room)
	room.set_cutscene(false)                     # he can walk about in the car while she talks to the whole town
	Story.busy = true
	p.set_calm({"speed": 62.0})
	await dark(false, 0.8)
	Audio.sfx("ride_motor", -10.0)
	await _beat(room, r, 2.0)
	for row in Content.captions.ah_open4:
		if not _ok(room, r) or _skipped:
			break
		world.hud.caption(Content.character_name(str(row[0])), str(row[1]), float(row[2]))
		await _beat(room, r, float(row[2]) + 0.25)
	await _beat(room, r, 2.4)
	if _ok(room, r):
		p.set_calm({})
		_next(5)

# ---------------------------------------------------------------- 5: the light
func _step5(r: int) -> void:
	var room = await _to("sx_sea", 1262, r)
	if room == null:
		return
	await DayGuest.prepare(_coming().map(func(g): return g[0]))
	if not _ok(room, r):
		return
	var p: Player = room.player
	var arthur := person(room, "arthur", Vector2(1096, 232), {"facing": 1})
	var she := person(room, "georgina", Vector2(1240, 200), {"sprite": "georgina_coat", "facing": 1})
	person(room, "tess", Vector2(1316, 250), {"facing": -1})
	person(room, "price", Vector2(1290, 236), {"facing": -1})
	nine = TrainNine.put(room, PLATFORM[0], PLATFORM[1], PLATFORM[2])
	nine.garland = true
	nine.door = 1.0
	if not book().has("hour"):
		await _light(room, r, arthur, she)
	if not _ok(room, r):
		return
	_all_light(room)
	_places(room)
	p.position = Vector2(1262, 240)
	she.position = Vector2(1250, 240)
	await _hour(room, r)
	if _ok(room, r):
		_next(6)

const DARK := 0.40

func _light(room, r: int, arthur: NPC, she: NPC) -> void:
	var p: Player = room.player
	var t := figure(room, "tess")
	var price := figure(room, "price")
	room.vis.set_darkness(DARK, 0.01)
	nine.glow = 0.55
	nine.skin = Color(0.5, 0.52, 0.62)
	_ride(she, TrainNine.DOOR, "stand", 1)
	_ride(t, TrainNine.WINDOWS[1])
	_ride(price, TrainNine.WINDOWS[2])
	var i := 0
	for g in _coming():
		_ride(_guest(room, g[0], Vector2(1300, 190), -1), 108.0 + 21.0 * (i % 15))
		i += 1
	p.position = Vector2(1262, 236)
	face(p, -1)
	pose(arthur, "attention")
	room.focus_camera(1190, 1.3, 190.0)
	_watch(room)
	await dark(false, 1.2)
	await _beat(room, r, 1.4)
	if not _ok(room, r):
		return
	# she looks at the gap, and there is a hand
	pose(p, "offer")
	await _press(room, r, short("odd arm"))
	if not _ok(room, r):
		return
	pose(p, "")
	var off: Array = _coming().map(func(g): return g[0])
	var fish: Object = room.vis.life
	await _ticks(room, r, 870, func(n: int):
		match n:
			2:
				nine.get_off(she)
				she.position = Vector2(1240, 214)
				pose(she, "walk")
			60:
				pose(she, "")
				pose(arthur, "lantern")
				Audio.sfx("chain_rise", 2.0, 0.0)
			80:
				pose(arthur, "attention")
			105:
				_shutter(room, 1, 150.0)
				_shutter(room, 2, 150.0)
				room.focus_camera(1300, 1.0)
				room.vis.set_darkness(0.62, 0.8)
				create_tween().tween_property(nine, "beams", 1.0, 0.8)
				create_tween().tween_property(nine, "glow", 0.0, 0.8)
				create_tween().tween_property(nine, "mirror", 1.0, 0.8)
				create_tween().tween_property(nine, "skin", Color.WHITE, 1.4)
				pose(she, "look_up")
			140, 175, 210, 245:
				var no: int = {140: 3, 175: 5, 210: 6, 245: 7}[n]
				_shutter(room, no, 150.0)
				room.vis.set_darkness({140: 0.7, 175: 0.78, 210: 0.86, 245: 0.92}[n], 0.6)
				if n == 140:
					room.focus_camera(760, 1.0)
			250:
				room.focus_camera(1130, 1.0)
			330:
				_shutter(room, 4, 72.0)
				Audio.sfx("nail_squeal", 0.0, 0.0, 0.7)
				pose(arthur, "watch")
			390:
				_shutter(room, 4, 150.0)
				room.vis.set_darkness(1.0, 0.8)
				pose(arthur, "attention")
				fish.play("gray_fish", "ahead")
			400:
				room.focus_camera(1060, 1.15, 180.0)
			470:
				Audio.play_music("late_piano", 2.0)
			600:
				fish.play("sea_school", "turn", "live")
			520:
				_leave_train("pip", r)
			640:
				_guests.pip.say("ah_open5_pip")
		if n > 2 and n < 60:
			she.position = Vector2(1240, lerpf(214.0, 240.0, n / 60.0))
		if n >= 560 and (n - 560) % 16 == 0 and (n - 560) / 16 < off.size() and off[(n - 560) / 16] != "pip":
			_leave_train(off[(n - 560) / 16], r)
		if n == 700:
			nine.get_off(t)
			nine.get_off(price)
			t.position = Vector2(1316, 250)
			price.position = Vector2(1290, 236))
	if not _ok(room, r):
		return
	_all_light(room)
	nine.get_off(she)
	nine.get_off(t)
	nine.get_off(price)
	for a in [t, price, she, p, arthur]:
		pose(a, "")
	var jump := _skipped
	_skipped = false
	if jump:
		_places(room)
	she.position = Vector2(1196, 240)
	p.position = Vector2(1226, 246)
	t.position = Vector2(1252, 252)
	price.position = Vector2(1284, 240)
	arthur.position = Vector2(1150, 236)
	face(arthur, 1)
	for a in [she, p, t, price]:
		face(a, -1)
	room.focus_camera(1186, 1.5, 204.0)
	await _beat(room, r, 0.6)
	if not _ok(room, r):
		return
	var post = [null]
	await _story()._talk(room, "ah_open5", {
		0: func(): pose(arthur, "attention"),
		1: func(): pose(arthur, "cap_off"),
		3: func(): pose(arthur, "watch"),
		4: func(): pose(arthur, ""),
		6: func():                                  # forty-nine envelopes, tied up with signal wire
			pose(arthur, "offer")
			post[0] = _story()._bit(room, arthur.position, func(n): _bundle(n, n.at_hand() + (Vector2(8, 7) if n.hand == arthur else Vector2.ZERO)), {"on": arthur, "own_light": true}),
		7: func():
			if is_instance_valid(post[0]):
				post[0].hand = price
			price.position = Vector2(1172, 250)
			pose(arthur, "")
			pose(price, "notebook"),
		8: func():
			if is_instance_valid(post[0]):
				post[0].hand = she
			pose(price, "")
			pose(she, "look_down")})
	if valid(room):
		if is_instance_valid(post[0]):
			post[0].queue_free()
		for a in [arthur, price, she]:
			pose(a, "")

func _leave_train(id: String, r: int) -> void:
	var g: DayGuest = _guests.get(id)
	var to: Array = _coming().filter(func(x): return x[0] == id)[0]
	if not is_instance_valid(g) or not is_instance_valid(nine) or not g.lifted:
		return
	nine.get_off(g)
	g.lifted = false
	g.position = Vector2(PLATFORM[0] + TrainNine.DOOR, 216)
	if await g.go(Vector2(to[1], to[2]), 84.0) and mine(r):
		g.stay(Vector2(to[1], to[2]), to[4], to[3])

## Shutter `no` stands `high` units above where it hung.
func _shutter(room, no: int, high: float, secs: float = 0.75) -> void:
	room.vis.rise(["shutter%d" % no], float(_heights.get(no, 0.0)) - high, secs)
	_heights[no] = high
	if high >= 150.0:
		_shine(room, 1640.0 - 160.0 * no, SEA_LIGHT, 0.22)
	if secs > 0.1:
		Audio.sfx("shutter_rise", -3.0, 0.03)

class Shine extends Node2D:                 # what a light asks of whoever it follows
	var dead := false
	var facing := 1
	var z := 0.0

## The light of a window reaches the people in front of it.
func _shine(room, x: float, col: Color, energy: float) -> void:
	for c in room.world_node.get_children():
		if c.has_meta("shine") and c.get_meta("shine") == [x, col]:
			return
	var at := Shine.new()
	at.position = Vector2(x, 244)
	at.set_meta("shine", [x, col])
	room.world_node.add_child(at)
	room.vis.add_follow_light(at, 118.0, col, energy, Vector2.ZERO, true)
	room.vis.glows.back()["flicker"] = "none"

const SEA_LIGHT := Color(0.66, 0.86, 0.80)
const SUN_LIGHT := Color(1.0, 0.84, 0.58)

func _all_light(room) -> void:
	for no in range(1, 8):
		if float(_heights.get(no, 0.0)) < 150.0:
			_shutter(room, no, 150.0, 0.01)
	room.vis.set_darkness(1.0, 0.3)
	nine.beams = 1.0
	nine.glow = 0.0
	nine.mirror = 1.0
	nine.skin = Color.WHITE

func _places(room) -> void:
	for g in _coming():
		if is_instance_valid(_guests.get(g[0])) and is_instance_valid(nine):
			nine.get_off(_guests[g[0]])
		var q := _guest(room, g[0], Vector2(g[1], g[2]), g[4], g[3])
		q.lifted = false
		q.plates = 0

static func _bundle(n: CanvasItem, at: Vector2) -> void:
	if SpriteLib.draw_thing(n, "letter_bundle", 0, at + Vector2(0, -2.5)):
		return
	n.draw_rect(Rect2(at + Vector2(-6, -7), Vector2(12, 9)), Color("1c1226"))
	for i in 6:
		n.draw_rect(Rect2(at + Vector2(-5.3 + 0.3 * (i % 2), -6.4 + i * 1.35), Vector2(10.4, 1.0)), Color("f2e6c8") if i % 2 == 0 else Color("d9c69c"))
	n.draw_line(at + Vector2(0, -7), at + Vector2(0, 2), Color("b5452e"), 1.0)

# ---------------------------------------------------------------- the hour
func _seen() -> int:
	var n := 0
	for i in VIEWS.size():
		n += 1 if int(book().get("hour", 0)) & (1 << i) else 0
	return n

func _gold(room, share: float, secs: float = 4.0) -> void:
	room.vis.mix(["sea_gold_a", "sea_gold_b"], share, secs)

var _drift := 0                                  # nines of minutes that have gone by without a window

func _clock() -> void:
	var gone_by := _seen() + _drift
	world.hud.set_timer("THE 6:15 LEAVES IN %d MINUTES" % maxi(HOUR - 9 * gone_by, 3), "Show Miss Crane the windows (%d OF 6)" % _seen())

func _hour(room, r: int) -> void:
	if not book().has("hour"):
		book()["hour"] = 64
	_drift = 0
	save()
	Audio.play_music("late_piano", 1.5)
	for i in VIEWS.size():
		if int(book().hour) & (1 << i):
			_sun(room, i, 0.1)
	_gold(room, _seen() / 6.0, 0.1)
	var arthur := figure(room, "arthur")
	arthur.position = After.parts.arthur.BOARD
	face(arthur, 1)
	pose(arthur, "")
	var t := figure(room, "tess")
	t.position = Vector2(1316, 240)
	pose(t, "phone")
	_arrived_plate(room)
	_arm(room, Vector2(1240, 246))
	room.release_camera()
	await dark(false, 0.6)
	if not _ok(room, r):
		return
	world.hud.refresh_objective()
	_clock()
	await _about(room, r, INF)
	if valid(room):
		world.hud.set_timer("")
		_let_go(room, room.player.position, room.player.position + Vector2(-20, -2))

## FIRST TRAIN: ARRIVED. He has had the word ready since 1939; the picture of the evenings after has it for good.
func _arrived_plate(room) -> void:
	var b = _story()._bit(room, Vector2(396, 200), func(n):
		if SpriteLib.draw_thing(n, "arrived_plate", 0, Vector2(8.8, -115)):
			return
		n.draw_rect(Rect2(-26, -119.4, 48, 9.6), Color("142c2a"))
		n.draw_string(UIKit.font_bold, Vector2(-24, -111.6), "ARRIVED", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color("efe6c8")), {"stay": true})
	b.modulate = Color.WHITE
	b.z_index = 1

func _sun(room, view: int, secs: float = 1.5) -> void:
	var no: int = SUNS[int(VIEWS[view][0])]
	room.vis.mix(["sun%d" % no], 1.0, secs)
	_shine(room, 1640.0 - 160.0 * no, SUN_LIGHT, 0.34)

## They walk where he wants to; at a window she stops by herself. True = there is nothing more to see, or the time is up.
func _about(room, r: int, limit: float) -> bool:
	var c: Couple = room.couple
	var idle := 0
	var t := 0
	var own_time := 0
	var said := {}
	var aim := 0.0
	_watch(room)
	while _ok(room, r) and is_instance_valid(c) and t < limit * 60.0 and not _skipped:
		if get_tree().paused or world.dialogue_active():
			await get_tree().physics_frame
			continue
		t += 1
		own_time += 1
		var s := _stick()
		idle = 0 if s.length() > 0.2 else idle + 1
		var step := s * 78.0 / 60.0 if s.length() > 0.2 else Vector2.ZERO
		if limit == INF and idle > IDLE:           # he stands and looks at the sea: after a good while she is curious about the next one
			aim = _nearest(c.position.x)
			step = Vector2(signf(aim - c.position.x) * 0.9, 0.0) if absf(aim - c.position.x) > 1.0 else Vector2.ZERO
		_stroll(room, c, Vector2(step.x, step.y * 0.6))
		c.position = c.position.clamp(Vector2(330, 238), Vector2(1640, 268))
		_guests_speak(room, c.position.x, said)
		if ["interact", "punch", "kick"].any(func(a): return Input.is_action_just_pressed(a)):
			_spoken_to(c.position.x)
		_fish_looks(room, c.position.x)
		if limit == INF:
			for i in VIEWS.size():
				if not int(book().hour) & (1 << i) and absf(c.position.x - float(VIEWS[i][0])) < 14.0:
					await _view(room, r, c, i)
					idle = 0
					own_time = 0
					break
			if own_time > OWN_TIME and own_time % 3600 == 0:
				_drift += 1
				_gold(room, minf((_seen() + _drift) / 6.0, 1.0))
				_clock()
			if _seen() + _drift >= VIEWS.size():
				break
		await get_tree().physics_frame
	if _ok(room, r) and _skipped and limit == INF:
		_gold(room, 1.0, 1.0)
	_unwatch()
	return _ok(room, r)

const IDLE := 20 * 60

func _nearest(x: float) -> float:
	var best := x
	var far := INF
	for i in VIEWS.size():
		var d := absf(float(VIEWS[i][0]) - x)
		if not int(book().hour) & (1 << i) and d < far:
			far = d
			best = float(VIEWS[i][0])
	return best

## Two seconds in which nobody says anything, then what the window is.
func _view(room, r: int, c: Couple, i: int) -> void:
	book()["hour"] = int(book().hour) | (1 << i)
	var v: Array = VIEWS[i]
	c.show_pose("stand")
	room.set_cutscene(true)
	room.focus_camera(float(v[0]), 1.4, 168.0)
	_watch(room)
	if v[0] == 680:
		Audio.sfx("whale", -8.0, 0.0, 1.5)
	await _beat(room, r, 2.0)
	if not _ok(room, r):
		return
	_sun(room, i)
	_gold(room, minf((_seen() + _drift) / 6.0, 1.0))
	var id: String = v[3] if v.size() > 2 and has(v[2]) else v[1]
	await _story()._talk(room, id)
	_watch(room)
	if _ok(room, r):
		save()
		_clock()
		room.set_cutscene(false)
		Story.busy = true
		room.player.set_calm({"speed": 0.0, "drop": false})
		room.release_camera()

func _guests_speak(room, x: float, said: Dictionary) -> void:
	for id in _guests:
		var g: DayGuest = _guests[id]
		if not is_instance_valid(g):
			continue
		var key := "ah_hour_" + str({"hollis_sister": "hollis", "strand_ed": "ed"}.get(id, id))
		if absf(g.position.x - x) < 34.0 and not said.has(id) and Content.bubbles.has(key):
			said[id] = true
			g.say(key)
	for row in [["arthur", "ah_hour_arthur", 0], ["price", "ah_hour_price", 0], ["tess", "ah_hour_tess", 0], ["tess", "ah_hour_odette", 1]]:
		var a := figure(room, row[0])
		var name_ := "%s%d" % [row[0], row[2]]
		if a != null and absf(a.position.x - x) < 34.0 and not said.has(name_) and (row[2] == 0 or said.has("away")):
			said[name_] = true
			bubbles(room, row[1])
		elif a != null and row[0] == "tess" and said.has("tess0") and absf(a.position.x - x) > 200.0:
			said["away"] = true

## A button beside somebody: he says it again.
func _spoken_to(x: float) -> void:
	var near: DayGuest = null
	for id in _guests:
		var g: DayGuest = _guests[id]
		if is_instance_valid(g) and absf(g.position.x - x) < 44.0 and (near == null or absf(g.position.x - x) < absf(near.position.x - x)):
			near = g
	if near == null:
		return
	var key := "ah_hour_" + str({"hollis_sister": "hollis", "strand_ed": "ed"}.get(near.id, near.id))
	if Content.bubbles.has(key):
		near.say(key)

func _fish_looks(room, x: float) -> void:
	var d := x - 1000.0
	var how := "far_west" if d < -150.0 else ("west" if d < -45.0 else ("ahead" if d < 45.0 else ("east" if d < 150.0 else "far_east")))
	room.vis.life.play("gray_fish", how)

# ---------------------------------------------------------------- 6: the 6:15
func _step6(r: int) -> void:
	var room = world.room
	if room.room_id != "sx_sea" or not is_instance_valid(nine) or not is_instance_valid(_guests.get("dot")):
		room = await _to("sx_sea", 1240, r)
		if room == null:
			return
		await DayGuest.prepare(_coming().map(func(g): return g[0]))
		if not _ok(room, r):
			return
		person(room, "arthur", After.parts.arthur.BOARD, {"facing": 1})
		person(room, "georgina", Vector2(1240, 244), {"sprite": "georgina_coat", "facing": -1})
		person(room, "tess", Vector2(1316, 240), {"facing": -1})
		person(room, "price", Vector2(1284, 238), {"facing": -1})
		nine = TrainNine.put(room, PLATFORM[0], PLATFORM[1], PLATFORM[2])
		nine.garland = true
		nine.door = 1.0
		room.player.position = Vector2(1262, 246)
		_all_light(room)
		_places(room)
		for i in VIEWS.size():
			_sun(room, i, 0.1)
		_gold(room, 1.0, 0.1)
		_arrived_plate(room)
		await dark(false, 0.8)
		if not _ok(room, r):
			return
	room.set_cutscene(true)
	Story.busy = true
	save()
	if not _ok(room, r):
		return
	Audio.stop_music(2.5)
	var price := figure(room, "price")
	for tries in 2:                                # twice he believes it, the third time he only looks at his watch
		price.position = room.player.position + Vector2(56, -4)
		face(price, -1)
		face(room.player, 1)
		room.focus_camera(room.player.position.x + 10.0, 1.4, 200.0)
		var yes := await ask(room, "ah_time", ["Yes.", "Not yet."]) == 0
		if not _ok(room, r):
			return
		if yes:
			break
		_arm(room, room.player.position)
		room.release_camera()
		await _about(room, r, 30.0)
		if not _ok(room, r):
			return
		_let_go(room, room.player.position, room.player.position + Vector2(-20, -2))
	await _leave(room, r)
	if _ok(room, r):
		await _opened(room, r)

## Who waves, and to whom. Not one word between the last box and the card (6_art.md 6.6, tick by tick).
func _leave(room, r: int) -> void:
	var p: Player = room.player
	var arthur := figure(room, "arthur")
	var she := figure(room, "georgina")
	var price := figure(room, "price")
	var t := figure(room, "tess")
	var dot: DayGuest = _guests.dot
	arthur.position = Vector2(1270, 232)
	she.position = Vector2(1238, 236)
	price.position = Vector2(1210, 238)
	p.position = Vector2(1318, 256)
	t.position = Vector2(1342, 258)
	dot.stay(Vector2(1398, 244), -1)
	dot.plates = 4
	for g in [["pip", 1470, 240], ["mara", 1510, 244], ["eli", 1534, 242], ["birdie", 1574, 246], ["benny", 1606, 242], ["hank", 1632, 246], ["abel", 1654, 242], ["lind", 1676, 244]]:
		if _guests.has(g[0]):
			_guests[g[0]].stay(Vector2(g[1], g[2]), -1)
	if is_instance_valid(_guests.get("otis")):           # somebody has to drive
		_ride(_guests.otis, TrainNine.WINDOWS[0] - 8.0, "drive")
	for a in [p, t, she]:
		face(a, -1)
	face(arthur, -1)
	face(price, 1)
	for a in [arthur, she, price, t, p]:
		pose(a, "")
	room.focus_camera(1300, 1.4, 200.0)
	await _story()._rest(room, 0.4)
	await _story()._talk(room, "ah_open6", {2: func(): pose(arthur, "attention"), 3: func(): pose(she, "look_up")})
	if not _ok(room, r):
		return
	pose(she, "")
	room.focus_camera(1414, 1.0)
	_watch(room)
	var set_down: Array = []
	await _ticks(room, r, 1130, func(n: int):
		match n:
			90:
				Audio.sfx("countdown_tick", -14.0)
			120:
				pose(she, "walk")
				face(she, 1)
			150:
				_ride(she, TrainNine.DOOR, "walk", 1)
			180:
				_ride(price, TrainNine.DOOR, "walk", 1)
			210:
				pose(she, "sit_back")
			240:
				pose(price, "")
				face(price, -1)
			300:
				face(arthur, 1)
			330:
				nine.open(false)
				Audio.sfx("door_iron", -4.0)
			350:
				pose(arthur, "flag_tap")
			375:
				arthur.position = Vector2(1270, 238)
				pose(arthur, "watch")
			420:
				pose(she, "walk")
				face(she, 1)
			560:
				pose(she, "sit_window")
			570:
				pose(arthur, "attention")
				Audio.sfx("whistle", 0.0, 0.0, 1.1)
			600:
				Audio.sfx("train_horn", -2.0, 0.0)
			630:
				nine.pull_out()
				Audio.sfx("car_jerk", -6.0)
			700:
				face(arthur, 1)
				pose(arthur, "flag_wave")
				Audio.play_music("walk_me_west", 3.0)
			720:
				pose(she, "hand_up")
			800, 820, 840, 860:
				dot.plates -= 1
				set_down.append(_plate_down(room, set_down.size()))
				Audio.sfx("plates", -7.0, 0.05, 0.8)
			870:
				dot.pose = "wave"
			890:
				pose(she, "sit_window")
				face(arthur, -1)
			900:
				pose(she, "hand_up")
				room.vis.mix(["sun1"], 1.0, 0.5)
			974:
				room.vis.mix(["sun2"], 1.0, 0.5)
			1020:
				pose(arthur, "attention")          # he does not look at his watch
		if n > 150 and n <= 210:
			nine.move_in(she, lerpf(TrainNine.DOOR, TrainNine.WINDOWS[1], (n - 150) / 60.0))
		if n > 180 and n <= 240:
			nine.move_in(price, lerpf(TrainNine.DOOR, TrainNine.WINDOWS[3], (n - 180) / 60.0))
		if n > 420 and n <= 560:
			nine.move_in(she, lerpf(TrainNine.WINDOWS[1], TrainNine.WINDOWS[4], (n - 420) / 140.0)))
	if _ok(room, r):
		nine.beams = 0.0

## Four plates on the edge of the platform: she needs both arms.
func _plate_down(room, i: int) -> Node2D:
	return _story()._bit(room, _plate_at(i), func(n): DayGuest.plate(n, Vector2.ZERO, true))

static func _plate_at(i: int) -> Vector2:
	return Vector2(1370.0 + i * 16.0, 251.0 + (i % 2) * 3.0)

# ---------------------------------------------------------------- the card, and the cap
func _opened(room, r: int) -> void:
	await dark(true, 1.4)
	if not _ok(room, r):
		return
	book()["opened"] = 1
	book()["day"] = LAST + 1
	book().erase("hour")
	After.prizes.give("inspector")
	GameState.set_flag("sx_day")
	GameState.add_note("ah_open")
	RoomVisuals.asked = {}
	_unwatch()
	await _plate("LINE 4", "GOES TO THE SEA", 4.0)
	room = await _to("sx_sea", 1330, r)
	if room == null:
		return
	save()
	var p: Player = room.player
	var arthur: NPC = person(room, "arthur", Vector2(1270, 236), {"facing": 1})
	arthur.position = Vector2(1270, 236)
	var t := person(room, "tess", Vector2(1352, 246), {"facing": 1})
	p.position = Vector2(1376, 250)
	face(p, 1)
	pose(arthur, "write_book")
	var plates: Array = range(4).map(func(i): return _story()._bit(room, _plate_at(i), func(n): DayGuest.plate(n, Vector2.ZERO)))      # somebody has eaten after all
	room.focus_camera(1360, 1.3, 200.0)
	_watch(room)
	await dark(false, 1.0)
	var held := [0]
	var stack = _story()._bit(room, p.position, func(n):
		for i in held[0]:
			DayGuest.plate(n, n.at_hand() + Vector2(2, -i * 2.1)), {"on": p})
	for i in 4:                                    # one by one
		await _press(room, r, short("odd take"), 4.0)
		if not _ok(room, r):
			return
		if not _skipped:
			await walk(room, p, _plate_at(i) + Vector2(-10, 3), 60.0)
			pose(p, "pickup")
			await _beat(room, r, 0.35)
		if not _ok(room, r):
			return
		plates[i].queue_free()
		Audio.sfx("plates", -9.0, 0.05, 0.9 + i * 0.05)
		held[0] = i + 1
		pose(p, "")
	_skipped = false
	face(p, -1)
	face(t, -1)
	await walk(room, p, Vector2(1316, 246), 80.0)
	if not _ok(room, r):
		return
	room.focus_camera(1300, 1.6, 204.0)
	face(p, -1)
	face(arthur, 1)
	pose(arthur, "")
	await _story()._talk(room, "ah_cap", {
		1: func(): pose(arthur, "write_book"),
		3: func():
			pose(arthur, "offer")
			_cap_on(room),
		4: func(): pose(arthur, "attention"),
		6: func(): pose(t, "laugh")})
	if not _ok(room, r):
		return
	_cap_on(room)
	if is_instance_valid(stack):
		stack.queue_free()
	pose(t, "")
	pose(arthur, "")
	arthur.position = After.parts.arthur.BOARD
	arthur.home = arthur.position
	arthur.talkable = true
	gone(room, "tess")
	_story()._done()
	close(room)
	music()

func _cap_on(room) -> void:
	After.prizes.wear("nico", "inspector")
	if valid(room):
		room.hats_on = true
		room.dress_player()

## White on black, over the dark sheet between two rooms.
func _plate(title: String, sub: String, secs: float) -> void:
	var l := PlateCard.new()
	l.title = title
	l.sub = sub
	SceneFlow.top_layer().add_child(l)
	var t := 0.0
	while t < secs and is_instance_valid(l) and After.job == self:
		t += 1.0 / 60.0
		l.modulate.a = clampf(minf(t / 0.6, (secs - t) / 0.6), 0.0, 1.0)
		if t > 1.0 and ["interact", "punch", "kick", "jump", "guard"].any(func(a): return Input.is_action_just_pressed(a)):
			t = maxf(t, secs - 0.6)
		await get_tree().physics_frame
	if is_instance_valid(l):
		l.queue_free()

class PlateCard extends Control:
	var title := ""
	var sub := ""
	func _ready() -> void:
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var m := size * 0.5
		draw_string(UIKit.font_big, Vector2(0, m.y - 4.0), title, HORIZONTAL_ALIGNMENT_CENTER, size.x, 34, UIKit.CREAM)
		draw_line(m + Vector2(-96, 8), m + Vector2(96, 8), UIKit.MUSTARD, 2.0)
		draw_string(UIKit.font_big, Vector2(0, m.y + 32.0), sub, HORIZONTAL_ALIGNMENT_CENTER, size.x, 18, UIKit.MUSTARD)

# ================================================================ AFTERWARDS
func ah_reply1(room) -> void:
	book()["reply"] = 1
	save()
	var dot: NPC = room.find_npc("dot")
	var x := dot.position.x if dot != null else 380.0
	_story()._open(room, x + 24.0)
	await _story()._go(room, room.player, Vector2(x + 46.0, room.walk_top + 26.0), 110.0)
	if valid(room):
		face(room.player, -1)
		face(dot, 1)
		await _story()._talk(room, "ah_reply1", {3: func(): pose(dot, "offer")})
	if valid(room):
		pose(dot, "")
	close(room)

# ================================================================ THE ROOF
## She is up there until they are married: whoever closed the game between his name and the photograph finds the note once more.
func note_hangs() -> bool:
	return GameState.check("act4_done & lamps>=100 & ah:drum>=8 & !ah:wed")

func _note_on_the_booth(room) -> void:
	gone(room, "tess")
	var b = _story()._bit(room, Vector2(212, 236), func(n):
		if SpriteLib.draw_thing(n, "roof_note", 0, Vector2(-13, -82)):
			return
		n.draw_set_transform(Vector2(0, -44), 0.05, Vector2.ONE)
		n.draw_rect(Rect2(-13, -9, 26, 18), Color("1c1226"))
		n.draw_rect(Rect2(-12.2, -8.2, 24.4, 16.4), Color("fbf2d6"))
		for i in 3:
			n.draw_string(UIKit.font_bold, Vector2(-11, -2.6 + i * 4.7), ["FOR N.  ROOF.", "BRING THE", "CLIPBOARD."][i], HORIZONTAL_ALIGNMENT_LEFT, -1, 4, Color("6a2a4a"))
		n.draw_set_transform(Vector2.ZERO), {"stay": true})
	b.modulate = Color.WHITE
	room.offer("roof_note", short("odd read"), short("odd read"), Vector2(212, 240), func(): world.toast("FOR N. ROOF. BRING THE CLIPBOARD.", UIKit.MUSTARD), Vector2(34, 40))

const SWITCH := Vector2(425, 262)               # her transmitter
const HER := Vector2(318, 266)

func ah_roof(room) -> void:
	var s := _story()
	var p: Player = room.player
	Audio.stop_music(1.2)
	open(room)
	p.drop_weapon()                                # whatever he came up with lies by the door
	room.focus_camera(320, 1.0, 130.0)
	p.position = Vector2(150, 286)
	face(p, 1)
	var t: NPC = s._tess(room, HER, 1)
	pose(t, "talk")
	var air := [true]
	var red = s._bit(room, Vector2(SWITCH.x, 232), func(n): _red_lamp(n, air[0]), {"live": true})
	red.modulate = Color.WHITE
	var cards = s._bit(room, HER, func(n): _cards(n, n.at_hand()), {"on": t})
	await s._rest(room, 5.0)                       # a hundred lamps
	if not valid(room):
		return
	room.focus_camera(306, 1.4, 196.0)
	await s._go(room, p, Vector2(262, 270), 60.0)
	var on: bool = await s._talk(room, "ah_roof_1", {0: func(): pose(t, ""), 1: func(): face(t, -1), 5: func(): pose(t, "look_down")})
	if not valid(room):
		return
	pose(t, "")
	if on:
		await s._go(room, t, SWITCH + Vector2(-14, 2), 70.0)
		if valid(room):
			room.focus_camera(380, 1.4, 190.0)
			await s._rest(room, 0.5)
	if not valid(room):
		return
	air[0] = false
	Audio.sfx("click", 2.0, 0.0)
	if is_instance_valid(cards):
		cards.queue_free()
	if on:
		var sail = s._bit(room, t.position + Vector2(0, -34), func(n): _sailing(n), {"live": true})
		sail.modulate = Color(0.86, 0.84, 1.0)
		Audio.sfx("paper", -4.0)
		await s._rest(room, 1.4)
		if valid(room):
			for i in Content.captions.ah_roof_cards.size():
				var row: Array = Content.captions.ah_roof_cards[i]
				world.hud.caption(Content.character_name(str(row[0])), str(row[1]), float(row[2]))
				if i == 1:
					air[0] = true                       # nobody looks at that lamp
				if not await s._rest(room, float(row[2])):
					return
	if not valid(room):
		return
	air[0] = true
	if on:
		await s._go(room, t, HER, 60.0)
	if not valid(room):
		return
	t.position = HER
	p.position = Vector2(284, 268)
	face(p, 1)
	face(t, -1)
	room.focus_camera(302, 1.7, 214.0)
	if on:
		await s._rest(room, 1.5)
	await s._talk(room, "ah_roof_2", {2: func():
		pose(t, "laugh"), 3: func(): pose(p, "offer")})
	if not valid(room):
		return
	pose(p, "")
	pose(t, "")
	var hundred: Dictionary = After.lamps.list()[-1]
	var strokes: Array = await SignField.ask("100. %s. %s" % [hundred.get("name", ""), hundred.get("keeper", "")], "101. The roof, 41 Kettle Street. Two keepers.")
	if not valid(room):
		return
	book()["sign"] = strokes
	room.vis.show_state("chair_bulb", false)       # (the picture of the roof has it from now on: not yet)
	book()["roof"] = 1
	if int(book().get("off", 0)) == 9:
		book()["off"] = 10
	GameState.add_note("ah_roof")
	save()
	Audio.sfx("stamp", -6.0)
	p.position = HER - Vector2(24, -1)
	on = await s._talk(room, "ah_roof_3", {4: func(): pose(p, "hold_sleeve")})
	if on:
		await s._rest(room, 0.5)
		if valid(room):
			_the_town_has_heard()
			room.focus_camera(330, 1.0, 130.0)
			for row in Content.captions.ah_roof_air:
				if not valid(room):
					return
				world.hud.caption(Content.character_name(str(row[0])) if row[0] != "narrator" else "", str(row[1]), float(row[2]))
				if not await s._rest(room, float(row[2])):
					return
	if not valid(room):
		return
	pose(p, "")
	face(t, 1)                                     # both turn round, slowly
	room.focus_camera(350, 1.5, 200.0)
	if on:
		await s._rest(room, 0.5)
	face(p, 1)
	if on:
		await s._rest(room, 0.8)
		on = await s._talk(room, "ah_roof_4", {4: func(): face(t, -1)})
	if not valid(room):
		return
	face(t, -1)
	room.pair_start("nico", "tess", "forehead", Vector2(HER.x - 10.0, HER.y))
	if on:
		await s._rest(room, 1.8)
	if not valid(room):
		return
	air[0] = false
	Audio.sfx("click", 2.0, 0.0)
	world.hud.caption("", "Click.", 1.4)
	if on:
		await s._rest(room, 2.0)
	if not valid(room):
		return
	_bulb(room)
	Audio.sfx("lamp_on", -4.0)
	toast("ah_101", UIKit.MUSTARD)
	Audio.play_music("walk_me_west", 1.5)
	if on:
		await s._rest(room, 1.6)
	if not valid(room):
		return
	room.pair_end(true)
	var chairs: Array = Story.ROOF_CHAIRS
	t.position = chairs[0]
	p.position = chairs[1]
	room.act(t, "sit", 1)
	room.act(p, "sit", -1)
	room.focus_camera(346, 1.2, 176.0)
	if on:
		await s._rest(room, 6.0)
	if valid(room):
		await _photograph(room)

## The photograph, and the roof after it.
func _photograph(room) -> void:
	await dark(true, 1.2)
	await _wedding(room)
	if not valid(room):
		return
	var p: Player = room.player
	room.act(p, "")
	p.position = Vector2(Story.ROOF_CHAIRS[1].x, room.walk_top + 6.0)
	_story()._done()
	_story()._tess(room, HER, -1)
	_story()._tess_stays(room, HER)
	music()
	close(room)
	await dark(false, 0.8)

## He had signed, and the game was closed before the photograph: it is what he comes back to.
func ah_wed(room) -> void:
	open(room)
	await _photograph(room)

func _the_town_has_heard() -> void:
	Audio.sfx("applause", -5.0)
	Audio.sfx("bus_horn", -10.0)
	Audio.sfx("dog_bark", -12.0)
	Audio.sfx("crowd_cheer", -10.0)
	Audio.sfx("car_bell", -12.0)

static func _red_lamp(n: CanvasItem, on: bool) -> void:
	var at := Vector2(0, -41)
	n.draw_rect(Rect2(at + Vector2(-2.4, 1), Vector2(4.8, 3)), Color("1c1226"))
	if on:
		for i in 4:
			n.draw_circle(at, 11.0 - i * 2.6, Color(1.0, 0.2, 0.16, 0.10 + 0.04 * i))
	if SpriteLib.draw_thing(n, "air_lamp", 1 if on else 0, at + Vector2(0, 4)):
		return
	n.draw_circle(at, 2.7, Color("1c1226"))
	n.draw_circle(at, 2.0, Color("ff5a48") if on else Color("5a2430"))

static func _cards(n: CanvasItem, at: Vector2) -> void:
	for i in 3:
		n.draw_set_transform(at + Vector2(1.0 + i, -1), -0.25 + i * 0.2, Vector2.ONE)
		if SpriteLib.draw_thing(n, "request_card", 0 if i == 2 else 1, Vector2(1.5, -4)):
			continue
		n.draw_rect(Rect2(-2.6, -7, 5.6, 8), Color("1c1226"))
		n.draw_rect(Rect2(-2.0, -6.4, 4.4, 6.8), Color("f6edd4"))
	n.draw_set_transform(Vector2.ZERO)

## The cards go over the parapet, one after the other, and take their time.
static func _sailing(n) -> void:
	for i in 7:
		var t: float = n.t - i * 0.16
		if t < 0.0 or t > 4.0:
			continue
		var at := Vector2(18.0 * t * (0.7 + 0.13 * i), -46.0 * t + 15.0 * t * t * 0.8 + sin(t * 4.0 + i) * 5.0)
		n.draw_set_transform(at, t * 1.6 + i, Vector2(absf(cos(t * 3.0 + i)) * 0.8 + 0.2, 1.0))
		if SpriteLib.draw_thing(n, "request_card", 0 if cos(t * 3.0 + i) > 0.0 else 1, Vector2.ZERO, Color(1, 1, 1, minf(4.0 - t, 1.0))):
			continue
		n.draw_rect(Rect2(-3, -4, 6, 8), Color(0.11, 0.07, 0.15, minf(4.0 - t, 1.0)))
		n.draw_rect(Rect2(-2.4, -3.4, 4.8, 6.8), Color(0.96, 0.93, 0.83, minf(4.0 - t, 1.0)))
	n.draw_set_transform(Vector2.ZERO)

## Lamp 101 hangs between the two chairs, and in its light one can read what somebody has written on the wall.
func _bulb(room) -> void:
	room.vis.show_state("chair_bulb")

# ================================================================ THE WEDDING
## One photograph, four sentences. The lamp in the window over the shop stays on a little longer than the picture.
func _wedding(room) -> void:
	book()["wed"] = 1
	save()
	var pile := PhotoPile.new()
	pile.still = Settings.flash < 0.5
	world.ui_layer.add_child(pile)
	world.ui_layer.move_child(pile, world.dialogue.get_index())       # over the room, under the words
	pile.follow(world.dialogue)
	Audio.play_music("walk_me_west", 1.0)
	await dark(false, 0.8)
	var lines: Array = own().wedding.map(func(w): return [w[0], "neutral", w[1], {"picture": w[3]}])
	await world.dialogue.play(lines)
	if world.dialogue.idx >= lines.size():
		pile.leave_a_light(SceneFlow.top_layer())
	await dark(true, 0.8)
	await pile.light_out()
	pile.queue_free()

## The photograph hangs in the frame that was always empty, from the evening after (it is in the picture of the shop).
func _wed_photo(room) -> void:
	if int(book().get("wed_file", 0)) == 0 and room.find_npc("tess") != null:
		book()["wed_file"] = 1
		(func():
			if await wait(room, 1.6) and _story().quiet(room):
				await bubbles(room, "ah_wed_file")).call()
