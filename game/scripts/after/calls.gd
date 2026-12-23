extends AfterPart
## NIGHT CALLS (docs/AFTER_HOURS.md, Calls): people ring Tess's show, the board has three cards, the bus is outside. This file is one
## call from tap to tap; what lies on the board and how hot a district is stands in call_board.gd, what he has to do in
## call_<kind>.gd (see call_kind.gd). Data and words: data/after/calls.json.
##
##   After.parts.calls.take("nc_oq_suds")        the call begins: black, two boxes, the bus, the street by night
##   After.parts.calls.open_board()              the three cards
##   await After.parts.calls.ended               (for tests) a call is over and its sheet closed: true = won
##   if not await calls.go_on("oq_brickrow", "x:40", r): return "lost"      a call that runs through several streets: the next one
##
## A call has no save of its own: whoever closes the game in the middle stands where he took it, and it is the first card again
## (book().out).

signal ended(won: bool)

const KIND := "res://scripts/after/call_%s.gd"

var state := ""                      # "" nothing runs, "air" on the way, "call" he is at it, "way" between two of its streets, "over" the sheet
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
	if int(_map("met").get(str(c.kind), 0)) == 0:
		secs *= num("record", "first", 1.2)      # the first call of a kind: a longer record
	return int(secs * 60.0 * (num("record", "relaxed", 1.35) if Settings.difficulty == "relaxed" else 1.0))

# ---------------------------------------------------------------- one call
## From the tap on the card to the sheet, and on to the next one: nobody waits for it. again = TRY AGAIN: straight there, no words.
func take(id: String, h: int = 0, again: bool = false) -> void:
	var c := find(id)
	if c.is_empty() or script_of(c) == "" or (After.job != self and After.why_not() != ""):
		return
	book()["out"] = id
	if not After.start(self):
		return
	run += 1
	var r := run
	row = c
	heat = maxi(0, h)
	state = "air"
	_count("taken")
	Audio.sfx("phone_click")
	Audio.stop_music(0.8)
	await curtain(true)
	if not mine(r):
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
	p.hp = clampi(p.hp + int(GameState.max_hp() * num("show", "bus_heal", 0.35)), 1, GameState.max_hp())
	if c.get("bus", true):              # the one on her own roof takes the stairs
		Audio.sfx("bus_horn", -6.0)
		var said: Array = own().get("bus", ["Bus is outside."])
		caption("tess_radio", str(said[int(book().taken) % said.size()]))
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
	if mine(r):
		await _over(res == "won", r)

## The call goes on in the next street: a short black, then dress() again. The record plays on, but its time stands still meanwhile.
## Whoever still stands in the last street stays there and is no longer counted. False = this try is over.
func go_on(id: String, spawn: String, r: int) -> bool:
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

func plays() -> String:
	match state:
		"air": return "none"             # it begins when he stands in the street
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
	return k

func _drop_kind() -> void:
	if kind != null and is_instance_valid(kind):
		if valid(world.room if world != null else null):
			kind.clear()
		kind.queue_free()
	kind = null

## Every street of the call, while the screen is black (World._load_room).
func dress(room: Node) -> void:
	if not state in ["air", "call", "way"] or kind == null:
		return
	_no_curtain()
	for n in room.npcs.duplicate():      # it is midnight: whoever stands here by day is asleep
		room.remove_npc(n)
	if After.lamps != null:
		After.lamps.enter(room)
	Night.fall(room)
	room.close_street()
	room.token_cap = kind.tokens()
	kind.dress(room)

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

## The record is over, and he is still busy: she has to say something.
func _fill_the_air() -> void:
	var list: Array = own().get("dead", []).filter(func(s): return not s in _dead_said and not str(s).begins_with("+"))
	if list.is_empty():
		_dead_said.clear()
		return
	var s: String = list[randi() % list.size()]
	_dead_said.append(s)
	caption("tess_radio", s)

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
	var care := kind.care() if kind != null else []
	if not care.is_empty():
		res.append([str(care[0]), int(care[1])])
	return res

# ---------------------------------------------------------------- it is over
func _over(won: bool, r: int) -> void:
	state = "over"
	var in_time := long == 0 or clock > 0
	var care := kind.care()
	var second := kind.second()
	var room: Node = world.room
	if won:
		room.do_hitstop(14)
		room.big_word(short("call handled"), Vector2(room.cam_x, 150), 1.0)
		Audio.sfx("chain_rise")
		var home: Array = own().get("home", [""])
		for e in kind.standing():
			e.lose_heart(str(home[randi() % home.size()]) if randf() < 0.4 else "")
		if not await wait(room, 0.8) or not mine(r):
			return
	Audio.stop_music(1.0)
	await kind.after(won)
	if not mine(r):
		return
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
	var word := await _sheet(won, marks, burn)
	ended.emit(won)
	if mine(r) or After.job == null:
		await _next(word)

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
	var res := {"title": str(row.card).to_upper() if won else short("call dead"), "sub": short("call no", int(book().get("won", 0))) if won else str(row.card),
		"marks": marks, "xp": Pay.xp(m, heat, part) if part > 0.0 else 0,
		"cash": Pay.cash(m, heat, part * (1.0 + 0.1 * maxi(0, burn - 1))) if won else 0,
		"tickets": Pay.tickets(m, heat, part) + (1 if burn >= 3 else 0) if won else 0}
	if heat > 0:
		res["third"] = [short("call heat"), str(heat)]
	var end: Array = row.get("end", [])
	if won and end.size() > 2:
		res["quote"] = [str(end[0]), str(end[2])]
	elif not won:
		var lost: Array = own().get("lost", [])
		if not lost.is_empty():
			var l: Array = lost[randi() % lost.size()]
			res["quote"] = [str(l[0]), str(l[2])]
	res["go"] = [short("call next"), "next", board.headline()] if won else [short("call again"), "again"]
	res["stay"] = [short("call stay"), "stay"]
	if won:
		res["more"] = [short("call others"), "board"]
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

## He stays in this street: the night is taken out of it while the screen is black, and by day its people are here again.
func stay() -> void:
	var here := str(world.room.room_id) if valid(world.room if world != null else null) else ""
	var x := int(world.room.player.position.x) if here != "" else 0
	var on_air := state != "air"
	_end()
	After.over(self)
	if here != "":
		await world.change_room(here, "x:%d" % x)
	_no_curtain()
	var said: Array = own().get("stay", [])
	if on_air and not said.is_empty():
		caption(str(said[0][0]), str(said[0][2]))

func _end() -> void:
	_drop_kind()
	state = ""
	clock = 0
	long = 0
	_bells = []
	GameState.night = false

func knocked_out(room: Node) -> bool:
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
	return short("call hang up")

func quit_note() -> String:
	return short("call hang up sub")

func give_up() -> void:
	run += 1
	board.lost(row, heat)
	stay()

func objective() -> String:
	return short("call way").replace("{call}", str(row.get("card", ""))) if After.job == self and state != "" else ""

# ---------------------------------------------------------------- the board
## The three cards. True = he has taken one.
func open_board() -> bool:
	return await board.open()

func pause_card() -> Dictionary:
	return board.pause_card()

func lamp_way(l: Dictionary) -> Dictionary:
	return board.lamp_way(l)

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
	if world != null and is_instance_valid(world):
		world.hud.caption(Content.character_name(who), Story.format_text(text), reading(text) + 0.6)
