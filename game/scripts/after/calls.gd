extends AfterPart
## NIGHT CALLS (docs/AFTER_HOURS.md, Calls): people ring Tess's show, the board has three cards, the bus is outside. This file is one
## call from tap to tap; what lies on the board and how hot a district is stands in call_board.gd, what he has to do in
## call_<kind>.gd (see call_kind.gd). Data and words: data/after/calls.json.
##
##   After.parts.calls.take("nc_oq_suds")        the call begins: black, two boxes, the bus, the street by night
##   After.parts.calls.first_call()              the very first one, straight from the telephone scene (story.gd)
##   After.parts.calls.open_board()              the three cards
##   await After.parts.calls.ended               (for tests) a call is over and its sheet closed: true = won
##   if not await calls.go_on("oq_brickrow", "x:40", r): return "lost"      a call that runs through several streets: the next one
##
## A call has no save of its own: whoever closes the game in the middle stands where he took it, and it is the first card again
## (book().out).

signal ended(won: bool)

const KIND := "res://scripts/after/call_%s.gd"

var state := ""                      # "" nothing runs, "air" on the way, "call" he is at it, "way" between two of its streets, "over" the sheet,
                                     # "lamp" the street of the lamp he has lit, "shop" a moment at the booth before the next one
var kind: CallKind = null
var row: Dictionary = {}
var heat := 0
var clock := 0                       # ticks the record still plays
var long := 0                        # how long it is; 0 = this call has none
var board := CallBoard.new()
var _dead := 0                       # ticks until Tess has to say something again
var _dead_said: Array = []
var _bells: Array = []
var _black: CanvasLayer
var twists: CallTwists = null        # what is different tonight
var _nudge_t := 0
var _nudge_room := ""
var _nudged: Dictionary = {}         # streets in which Tess has mentioned the board
var _nudges: Array = []              # when she did, in seconds of play
var _nudge_i := 0
var _slip_t := 0                     # ticks the small light of the lines still blinks
var _song := ""                      # what the record is, as long as it plays
var scripts: Dictionary = {}         # for tests: kind -> a script that is played instead

func _ready() -> void:
	board.calls = self

# ---------------------------------------------------------------- data
## A line of own.calls, own.hats or own.odd.
func find(id: String) -> Dictionary:
	for t in ["calls", "hats", "odd"]:
		for c in own().get(t, []):
			if c.id == id:
				var res: Dictionary = c.duplicate()
				res["table"] = t
				if not res.has("kind"):
					res["kind"] = "hat" if t == "hats" else "odd"
				return res
	return {}

## The script that plays this call; "" = nobody has written it.
func script_of(c: Dictionary) -> String:
	var p: String = scripts.get(str(c.kind), KIND % str(c.kind))
	return p if ResourceLoader.exists(p) else ""

## What he knows of this call: [how often he has won it, the most bells].
func known(id: String) -> Array:
	return _map("best").get(id, [0, 0])

func _map(key: String) -> Dictionary:
	if not book().get(key) is Dictionary:
		book()[key] = {}
	return book()[key]

func _count(key: String, n: int = 1) -> int:
	book()[key] = int(book().get(key, 0)) + n
	return book()[key]

## The two boxes before the bus: the first time as they stand, later "again" if there is one.
func _air(c: Dictionary) -> Array:
	var again: Array = c.get("again", [])
	return again if not again.is_empty() and int(known(str(c.id))[0]) > 0 else c.get("air", [])

## What a man in a hat gives him for his next call: "xp" (the stamped card), "candle" (for a dark street). put = one more of it;
## without a number: how many he has.
func gift(key: String, put: int = 0) -> int:
	if put != 0:
		_map("gift")[key] = maxi(0, int(_map("gift").get(key, 0)) + put)
	return int(_map("gift").get(key, 0))

## So many minutes this call is worth, for pay (own.num.minutes).
func minutes(c: Dictionary) -> float:
	return num("minutes", "first" if c.get("once", false) else str(c.kind), 2.0)

func record(c: Dictionary) -> int:
	var secs := float(c.get("rec", num("record", str(c.kind), 0.0)))
	if str(c.kind) == "shutter":                 # there it is no goal but the time he has to hold out: a longer one would be no favor
		return int(secs * 60.0)
	if int(_map("met").get(str(c.kind), 0)) == 0:
		secs *= num("record", "first", 1.2)      # the first call of a kind: a longer record
	if "tess" in c.get("twists", []):            # she is out there herself, and has put on a long one
		secs = maxf(secs, float(own().twists.tess.get("rec", 240.0)))
	elif heat >= int(num("heat", "top", 10.0)):
		secs *= num("heat", "record_10", 0.9)
	return int(secs * 60.0 * (num("record", "relaxed", 1.35) if Settings.difficulty == "relaxed" else 1.0))

# ---------------------------------------------------------------- one call
## From the tap on the card to the sheet, and on to the next one: nobody waits for it. again = TRY AGAIN: straight there, no words.
func take(id: String, h: int = 0, again: bool = false) -> void:
	var c := find(id)
	if c.is_empty() or script_of(c) == "" or (After.job != self and After.why_not() != ""):
		return
	var moment := "" if again else _moment()
	book()["out"] = id
	if not After.start(self):
		return
	_slip_off()
	run += 1
	var r := run
	var on_board := board.begin(id)
	row = c
	row["twists"] = on_board.get("twists", []).duplicate()
	row["hot"] = on_board.get("hot", false)
	heat = maxi(0, h)
	state = "air"
	_count("taken")
	Audio.sfx("phone_click")
	Audio.stop_music(0.8)
	await curtain(true)
	if not mine(r):
		return
	_drop_kind()
	if moment != "" and not await _shop(moment, r):
		return
	if not again and not _air(c).is_empty():
		await world.say_lines(_air(c))
	if not mine(r):
		return
	if not await Packs.need(str(c.room), true):      # no connection, and he does not want to wait
		stay()
		return
	Night.begin()
	kind = _kind(c, r)
	var p: Player = world.room.player
	p.hp = GameState.max_hp() if again else clampi(p.hp + int(GameState.max_hp() * num("show", "bus_heal", 0.35)), 1, GameState.max_hp())
	if c.get("bus", true):              # the one on her own roof takes the stairs
		Audio.sfx("bus_horn", -6.0)
		var said: Array = own().get("bus", ["Bus is outside."])
		caption("tess_radio", str(said[(int(book().taken) - 1) % said.size()]))
	if not await world.change_room(str(c.room), "x:%d" % int(c.at)) or not mine(r):
		return
	state = "call"
	long = record(c)
	clock = long
	_dead = 0
	_song = str(c.get("song", Content.room(str(c.room)).get("music", "old_quarter")))
	Audio.play_music(_song, 0.1)
	if int(_map("met").get(str(c.kind), 0)) < 3:
		kind.tess("hint")
	var res: String = await kind.play()
	if mine(r) and valid(world.room if is_instance_valid(world) else null):
		await _over(res == "won", r)

## The call goes on in the next street: a short black, then dress() again. The record plays on, but its time stands still meanwhile.
## Whoever still stands in the last street stays there and is no longer counted. False = this try is over.
func go_on(id: String, spawn: String, r: int) -> bool:
	while mine(r) and valid(world.room) and nico_down():      # he lies at the corner: nobody carries him round it
		await get_tree().physics_frame
	if not mine(r) or kind == null or state != "call":
		return false
	state = "way"
	kind.men = kind.men.filter(func(e): return not is_instance_valid(e) or e.dead or e.counted)
	Night.begin()
	var there: bool = await world.change_room(id, spawn)
	if not mine(r):
		return false
	state = "call"
	return there

func nico_down() -> bool:
	return world.room.player == null or world.room.player.dead or world.room.player.hp <= 0

func plays() -> String:
	match state:
		"air": return "none"             # it begins when he stands in the street
		"shop": return ""
		"call", "way": return _song if clock > 0 or long == 0 else "none"
	return ""

func _kind(c: Dictionary, r: int) -> CallKind:
	_drop_kind()
	var k: CallKind = load(script_of(c)).new()
	k.name = "Kind"
	k.part = self
	k.row = c
	k.heat = heat
	k.r = r
	add_child(k)
	twists = CallTwists.new()
	twists.calls = self
	twists.kind = k
	return k

func _drop_kind() -> void:
	if kind != null and is_instance_valid(kind):
		if valid(world.room if world != null else null):
			if twists != null:
				twists.clear()
			kind.clear()
		kind.queue_free()
	twists = null
	kind = null

## Every street of the call, while the screen is black (World._load_room).
func dress(room: Node) -> void:
	if state == "shop":
		room.close_street()
		return
	if not state in ["air", "call", "way", "lamp"] or (kind == null and state != "lamp"):
		return
	_no_curtain()
	for n in room.npcs.duplicate():      # it is midnight: whoever stands here by day is asleep
		room.remove_npc(n)
	if After.lamps != null:
		After.lamps.enter(room)
	Night.fall(room)
	room.close_street()
	if state == "lamp":
		return
	Ahead.turn_to(kind.ahead() + twists.ahead())
	room.token_cap = kind.tokens()
	kind.dress(room)
	twists.dress(room, state == "air")

func tick(room: Node) -> void:
	if state != "call" or kind == null:
		return
	if clock > 0:
		clock -= 1
		if clock == 0:
			Audio.stop_music(1.4)
			_dead = 240
	elif long > 0:
		_dead -= 1
		if _dead <= 0:
			_dead = 900
			_fill_the_air()
	kind.hearts()
	twists.tick()
	kind.tick()
	if kind == null:
		return
	var c := kind.counter()
	world.hud.set_timer(str(c[0]), str(c[1]) if str(c[1]) != "" else time(clock))
	var b := bells()
	if b != _bells:
		_bells = b
		world.hud.job.bells(b)

## A foe of this call has an errand of its own: the kind knows what it means (AfterPiece.errand).
func errand_call(_room: Node, e: Enemy, event: String, i: int) -> void:
	if kind != null and state == "call":
		kind.errand(e, event, i)

## The record is over, and he is still busy: she has to say something, nothing twice in a show. A line with a "+" only comes right after the
## one before it: she has a cowbell, and she is not going to use it.
func _fill_the_air() -> void:
	var all: Array = own().get("dead", [])
	var last := all.find(_dead_said[-1]) if not _dead_said.is_empty() else -1
	var s := ""
	if last >= 0 and last + 1 < all.size() and str(all[last + 1]).begins_with("+") and not all[last + 1] in _dead_said:
		s = all[last + 1]
	else:
		if has("nc_odd_cat"):                    # the cat has the run of the desk now
			all = all + own().get("dead_cat", [])
		var list: Array = all.filter(func(l): return not l in _dead_said and not str(l).begins_with("+"))
		if list.is_empty():
			_dead_said.clear()
			return
		s = list[randi() % list.size()]
	_dead_said.append(s)
	caption("tess_radio", s.trim_prefix("+"))

static func time(ticks: int) -> String:
	var s := ceili(ticks / 60.0)
	return "%d:%02d" % [s / 60, s % 60] if s > 0 else ""

## The two that are still to be had while he is at it: the record's, and the kind's own.
func bells() -> Array:
	var res: Array = []
	var second := kind.second() if kind != null else []
	if not second.is_empty():
		res.append(second)
	elif long > 0:
		res.append([short("call record").replace("{t}", time(long)), 1 if clock > 0 else 0])
	var care := twists.care(kind.care()) if kind != null else []
	if not care.is_empty():
		res.append([str(care[0]), int(care[1])])
	return res

# ---------------------------------------------------------------- it is over
func _over(won: bool, r: int) -> void:
	state = "over"
	var in_time := long == 0 or clock > 0
	var care := twists.care(kind.care())
	var second := kind.second()
	var room: Node = world.room
	twists.over(won)
	if won:
		room.do_hitstop(14)
		room.big_word(short("call handled"), Vector2(room.cam_x, 114), 1.0)      # above the heads: somebody says his goodbye below it
		Audio.sfx("chain_rise")
		var home: Array = own().get("home", [""])
		var left := kind.standing()
		var speaker := randi() % left.size() if not left.is_empty() and randf() < 0.7 else -1      # one of them says it, not all at once
		for i in left.size():
			left[i].lose_heart(str(home[randi() % home.size()]) if i == speaker else "")
		if not await wait(room, 0.8) or not mine(r):
			return
		_sweep(room)
	Audio.stop_music(1.0)
	await kind.after(won)
	if not mine(r):
		return
	if won:
		After.prizes.sip(world.room)
	var marks: Array = [[short("call bell"), won]]
	if not second.is_empty():
		marks.append([str(second[0]), won and int(second[1]) == 2])
	elif long > 0:
		marks.append([short("call record").replace("{t}", time(long)), won and in_time])
	if not care.is_empty():
		marks.append([str(care[0]), won and int(care[1]) != 0])
	var burn := marks.filter(func(m): return m[1]).size()
	if won:
		await _count_won(burn, r)
		if not mine(r):
			return
		state = "over"
	else:
		board.lost(row, heat)
	if valid(world.room) and nico_down():        # he fell while the last note was playing: it counts as it stands, and he is helped up
		get_up(world.room)
	var word := await _sheet(won, marks, burn)
	ended.emit(won)
	if (mine(r) or After.job == null) and board.signed:
		await _three_o_clock()
	if mine(r) or After.job == null:
		await _next(word)

## The street is swept before the lamp and the sheet: money he had no time to pick up is his, and brooms and shovels lie about no longer.
func _sweep(room: Node) -> void:
	var cash := 0
	for p in room.pickups.duplicate():
		if p.kind == "cash" and not p.collected:
			cash += p.amount
		elif p.kind != "weapon":
			continue
		room.remove_pickup(p)
	if cash > 0:
		GameState.add_cash(cash)
		room.float_text(room.player.position + Vector2(0, -74), "+$%d" % cash, UIKit.CASHC)

func _count_won(burn: int, r: int) -> void:
	var id := str(row.id)
	var was := known(id)
	_map("best")[id] = [int(was[0]) + 1, maxi(int(was[1]), burn)]
	_map("met")[str(row.kind)] = int(_map("met").get(str(row.kind), 0)) + 1
	_count("won")
	book().erase("out")
	await board.won(row, heat, burn, r)

func _sheet(won: bool, marks: Array, burn: int) -> String:
	var m := minutes(row)
	var part := 1.0 if won else (1.0 / 3.0 if kind.share() >= 0.5 else 0.0)
	part *= board.bonus(row)
	var card := 1.0
	if won and gift("xp") > 0:       # a card stamped by the foreman of the Ironworks (hats.gd) is worth 10 percent, once
		gift("xp", -1)
		card = 1.1
	var res := {"title": str(row.card).to_upper() if won else short("call dead"), "sub": short("call no", int(book().get("won", 0))) if won else str(row.card),
		"marks": marks, "xp": Pay.xp(m, heat, part * card) if part > 0.0 else 0,
		"cash": Pay.cash(m, heat, part * (1.0 + 0.1 * maxi(0, burn - 1))) if won else 0,
		"tickets": Pay.tickets(m, heat, part) + (1 if burn >= 3 else 0) if won else 0}
	if heat > 0:
		res["third"] = [short("call heat"), str(heat)]
	var rows: Array = []
	if part > 0.0 and board.bonus(row) > 1.0:
		rows.append([short("call last"), short("call last pay", board.bonus(row))])
	if won and board.signed:                     # the ninth of the night: three o'clock
		var off := num("show", "signoff", 3.0)
		res.xp += Pay.xp(off)
		res.tickets += Pay.tickets(off)
		rows.append([short("call signoff"), short("call signoff pay", Pay.tickets(off))])
	if not rows.is_empty():
		res["rows"] = rows
	var end: Array = row.get("end", [])
	if won and end.size() > 2:
		res["quote"] = [str(end[0]), str(end[2])]
	elif not won:
		var lost: Array = own().get("lost", [])
		if not lost.is_empty():
			var l: Array = lost[randi() % lost.size()]
			res["quote"] = [str(l[0]), str(l[2])]
	if won and not book().get("heat_told", false) and board.lamps_done(str(row.get("place", ""))):
		book()["heat_told"] = true               # the first district that burns: from now on its calls grow hotter with every one he wins
		res["quote"] = ["tess", short("call hotter")]
	res["go"] = [short("call next"), "next", board.headline()] if won else [short("call again"), "again"]
	res["stay"] = [short("call stay"), "stay"]
	if won and str(row.id) == CallBoard.FIRST:   # now the board opens for the first time
		res["go"] = [short("call next"), "board", short("call board first")]
	elif won and board.headline() == "":
		res["go"] = [short("call stay"), "stay"]
	elif won and board.others() > 0:
		res["more"] = [short("call others n", board.others()), "board"]
	return await After.finish(self, res, ["next", "board", "again"])

## The answer of the sheet. The next card lies on the button already.
func _next(word: String) -> void:
	match word:
		"again":
			take(str(row.id), maxi(0, heat - 1), true)
		"next":
			if not await board.go():
				stay()
		"board":
			if not await open_board():
				stay()
		_:
			stay()

## Sign-off: she says good night to the town, on the dark street, and then the lines light up again at midnight.
func _three_o_clock() -> void:
	board.signed = false
	_dead_said.clear()
	var all: Array = own().get("closing", [])
	var shows := int(book().get("shows", 1))
	if not all.is_empty() and valid(world.room):
		await world.say_lines([all[shows - 1] if shows <= all.size() else all[randi() % all.size()]])

## He stays in this street: the night is taken out of it while the screen is black, and by day its people are here again.
func stay() -> void:
	var here := str(world.room.room_id) if valid(world.room if world != null else null) else ""
	var x := int(world.room.player.position.x) if here != "" else 0
	var on_air := state in ["call", "over", "lamp"]
	_end()
	After.over(self)
	if here != "":
		await world.change_room(here, "x:%d" % x)
	_no_curtain()
	var said: Array = own().get("stay", [])
	if on_air and not said.is_empty():
		var l: Array = said[int(book().get("taken", 0)) % said.size()]
		caption(str(l[0]), str(l[2]))

func _end() -> void:
	_drop_kind()
	state = ""
	clock = 0
	long = 0
	_bells = []
	GameState.night = false

func knocked_out(room: Node) -> bool:
	if state == "over" or (state == "call" and kind != null and kind.decided()):      # it is decided already, and the sheet is on its way
		get_up(room)
		return true
	run += 1
	var r := run
	var was := state
	state = "over"
	Audio.stop_music(1.2)
	if not await wait(room, 1.4) or not mine(r) or kind == null:
		return true
	if was != "call":
		get_up(room)
		return true
	board.lost(row, heat)
	if twists != null:
		twists.over(false)
	var word := await _sheet(false, [], 0)
	get_up(room)
	ended.emit(false)
	_next.call_deferred(word)
	return true

func dropped() -> void:
	_no_curtain()
	_drop_kind()
	state = ""
	_bells = []

func quit_word() -> String:
	return short("call hang up") if not state in ["over", "lamp"] else ""      # (it is won, and he is on his way to the lamp: hanging up would cost him his pay)

## An odd call cannot be lost: whoever hangs up finds it on the board again, as if he had walked out of the street.
func _odd() -> bool:
	return str(row.get("kind", "")) == "odd"

func quit_note() -> String:
	return short("call hang up odd" if _odd() else "call hang up sub")

func quit_ask() -> String:
	return "%s? %s." % [quit_word(), quit_note()] if _odd() else super.quit_ask()

func give_up() -> void:
	run += 1
	if not _odd():
		board.lost(row, heat)
	stay()

func objective() -> String:
	return short("call way").replace("{call}", str(row.get("card", ""))) if After.job == self and state != "" else ""

# ---------------------------------------------------------------- the board, and the ways to it
## The three cards. True = he has taken one.
func open_board(place: String = "") -> bool:
	return await board.open(place)

## Straight from the telephone scene in the shop: her four men, or the board if he has met them.
func first_call() -> void:
	if int(known(CallBoard.FIRST)[0]) == 0 and board.can_come(find(CallBoard.FIRST)):
		take(CallBoard.FIRST)
	else:
		await open_board()

## The switchboard in the record shop, and on the roof while she broadcasts from there.
func use_switchboard(_room: Node, _prop: Node) -> void:
	await open_board()

## The same place while Tess is at his side: a cup, and what she has written on it.
func use_paper_cup(_room: Node, _prop: Node) -> void:
	await board.tell_closed("cup")

func pause_card() -> Dictionary:
	return board.pause_card()

func lamp_way(l: Dictionary) -> Dictionary:
	return board.lamp_way(l)

# ---------------------------------------------------------------- what goes on between two calls
const LATER := ["nc_odd_fourteen", "nc_odd_harold", "nc_odd_glove"]      # after these nobody wants another scene at once

## A scene of the story waits at the booth: it is played on the way to the next call. Never two within three calls, and not right after a
## call that was one itself.
func _moment() -> String:
	var story: Node = After.parts.get("story")
	var won := int(book().get("won", 0))
	if story == null or won == 0 or won - int(book().get("moment", -9)) < int(num("show", "rest", 3.0)):
		return ""
	if After.job == self and (str(row.get("table", "")) == "hats" or str(row.get("id", "")) in LATER):
		return ""
	return str(story.due(_booth()))

## Where Tess is with her microphone: a moment never plays in an empty shop (story.gd).
func _booth() -> String:
	var story: Node = After.parts.get("story")
	return story.booth() if story != null and story.has_method("booth") else "int_records"

## By way of the shop: the moment there, and then the call he has tapped. False = this try is over.
func _shop(id: String, r: int) -> bool:
	if not await _into_shop(r, _booth()):
		return false
	book()["moment"] = int(book().get("won", 0))
	var story: Node = After.parts.get("story")
	if not await story.ah_visit(world.room) and mine(r):
		await After.on_event(world.room, id)
	if not mine(r):
		return false
	state = "air"
	Audio.stop_music(0.8)
	await curtain(true)
	return mine(r)

func _into_shop(r: int, id: String = "int_records") -> bool:
	state = "shop"
	GameState.night = false
	if not await world.change_room(id, "x:226") or not mine(r):
		return false
	_no_curtain()
	return true

## The card without words: whoever is on line three. Afterwards the board lies there as before.
func line3(id: String) -> void:
	if not After.start(self):
		return
	_slip_off()
	run += 1
	var r := run
	if str(world.room.room_id) != "int_records" or state != "":
		state = "air"
		await curtain(true)
		if not mine(r):
			return
		_drop_kind()
		if not await _into_shop(r):
			return
	state = "shop"
	book()["moment"] = int(book().get("won", 0))
	await After.on_event(world.room, id)
	if mine(r) and not await open_board():
		stay()

## Another street, to see its lamp go on: black for a moment, then he stands there.
func to_lamp(id: String, x: int, r: int) -> bool:
	_drop_kind()
	var was := state
	state = "lamp"
	Night.begin()
	if not await world.change_room(id, "x:%d" % (x - 74 if x > 160 else x + 74), true) or not mine(r):
		state = was
		return false
	return true

func has_streets_ready(id: String) -> bool:
	return Packs.missing(id).is_empty()

# ---------------------------------------------------------------- the nudge
func _physics_process(_d: float) -> void:
	if world == null or not is_instance_valid(world):
		_slip_t = 0                  # he has left for the title: the light does not go on blinking in another game
		return
	if not valid(world.room):
		return
	if _slip_t > 0:
		_slip_t -= 1
		if After.job == null and _slip_t % 30 == 0:
			world.hud.job.slip(short("call nudge") if (_slip_t / 30) % 2 == 1 else "", "nc_clear")
	var here := str(world.room.room_id)
	if here != _nudge_room:
		_nudge_room = here
		_nudge_t = 0
	if After.job != null or _nudged.has(here) or Content.room(here).get("kind", "") == "interior":
		return
	if not world.can_open_menu() or world.room.combat_active() or Story.busy:
		_nudge_t = 0
		return
	_nudge_t += 1
	if _nudge_t >= int(num("show", "nudge", 5400.0)) and _nudge_t % 60 == 0 and board.closed() == "":
		nudge(here)

## In the open city Tess mentions the board: once in a street, twice at most in an hour of play.
func nudge(here: String) -> void:
	var now := float(GameState.stats.get("playtime", 0.0))
	_nudges = _nudges.filter(func(t): return now - t < 3600.0 and t <= now)
	_nudged[here] = true
	var all: Array = own().get("nudge", [])
	if _nudges.size() >= int(num("show", "nudge_hour", 2.0)) or all.is_empty():
		return
	_nudges.append(now)
	caption("tess_radio", str(all[_nudge_i % all.size()]))
	_nudge_i += 1
	_slip_t = 480

func _slip_off() -> void:
	if _slip_t > 0:
		_slip_t = 0
		world.hud.job.slip()

# ---------------------------------------------------------------- black, and words over the picture
## Black between the street and the text boxes: they are to be seen, the street is not.
func curtain(on: bool, secs: float = 0.3) -> void:
	if not on:
		_no_curtain()
		return
	if _black == null:
		_black = CanvasLayer.new()
		_black.layer = 5
		var c := ColorRect.new()
		c.color = Color(SceneFlow.DARK, 0.0)
		c.set_anchors_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_black.add_child(c)
		add_child(_black)
	world.hud.hush = true
	if valid(world.room):
		world.room.set_cutscene(true)
	var tw := create_tween()
	tw.tween_property(_black.get_child(0), "color:a", 1.0, secs)
	await tw.finished

func _no_curtain() -> void:
	if _black != null:
		_black.queue_free()
		_black = null
	if world != null and is_instance_valid(world) and world.hud != null:
		world.hud.hush = false

func caption(who: String, text: String) -> void:
	if who == "tess_radio" and twists != null and twists.has("tess") and state == "call":
		who = "tess"                             # tonight she stands beside him
	if world != null and is_instance_valid(world):
		world.hud.caption(Content.character_name(who), Story.format_text(text), reading(text) + 0.6)
