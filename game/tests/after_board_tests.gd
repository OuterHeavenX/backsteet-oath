extends "res://tests/after_base.gd"
## Night Calls: the board (what lies on it, for thousands of boards), the show from midnight to three, the ways to the board, what is different
## tonight, and the lamp scene. The kinds are quiet dummies (after_quiet_kind.gd) wherever it is not about them.

const PARTS := ["deal_young", "deal_town", "deal_end", "deal_lamps", "deal_all", "first", "show", "signoff", "losses", "middle", "wrong", "streets", "keep", "young", "ngplus",
	"ways", "closed", "nudge", "moment", "line3", "lamp_here", "lamp_there", "lamp_pause", "father", "rhythm", "rain", "tess", "sleepers", "baby", "shy", "shyhit", "big", "window",
	"friend", "price", "heat5", "whistle", "tuna", "bus", "fish", "cart", "cab", "pipes", "gate", "tide", "jets", "still", "fall", "looks", "panes"]
const KINDS := ["clear", "shutter", "paint", "chase", "duel", "dark", "walk", "carry", "haul", "hat", "odd"]
const QUIET := "res://tests/after_quiet_kind.gd"

var c: Node
var b: CallBoard

## An evening with every street known and every kind played by a dummy; `clear` = that one is played for real.
func _city(at: String = "oq_kettle", opts: Dictionary = {}, clear: bool = false) -> void:
	await evening(at, "x:700", opts)
	GameState.set_flag("calls_told")
	_know()
	c = After.parts.calls
	c.scripts = {}
	for k in KINDS:
		if not (clear and k == "clear"):
			c.scripts[k] = QUIET
	b = c.board
	b._rows = []
	c._nudged = {}
	c._nudges = []

func _know() -> void:
	for r in Content.rooms:
		GameState.visited[r] = true

## The call goes on until the board says it is over: won at once.
func _win() -> void:
	c.kind.says = "won"
	await until(func(): return w.top_menu() is ResultSheet, 1500)

func _ends(word: String) -> void:
	await press_sheet(word)

func _boxes() -> void:
	for i in 60:
		if not w.dialogue_active():
			return
		await tap("punch", 2)
		await frames(6)

## Through the boxes on black until he stands in the street.
func _ride() -> bool:
	for i in 400:
		if c.state == "call":
			await frames(4)
			return true
		if w.dialogue_active():
			await tap("punch", 2)
		await frames(4)
	return false

func _open() -> bool:
	return await until(func(): return w.top_menu() is CardBoard, 600)

func _choose(id: String) -> void:
	var m: CardBoard = w.top_menu()
	m._born = 0
	m._choose(id)
	await frames(6)

# ---------------------------------------------------------------- the dice
## `count` boards, one after the other, each played by somebody who takes any of the cards; every rule is looked at every time.
func _deals(what: String, count: int, seen_all: bool, taste: int = 0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1988
	var seen := {}
	var thin := 0
	var bad: Array = []
	var odd_one := [0, 0]
	var hot := 0
	for i in count:
		var s: int = b.slot()
		var show := b._int("shows")
		var list: Array = b.cards()
		var all: Array = b.open_calls()
		if list.is_empty():
			bad.append("%d: empty" % i)
			break
		if list.size() < 3:
			thin += 1
		var taught: bool = show == 0 and s < 3
		var places := {}
		var kinds := {}
		var last: Array = b._list("callers")
		var bent: bool = list.size() == 1
		for e in list:
			var r: Dictionary = c.find(e.id)
			seen[e.id] = true
			if not b.can_come(r):
				bad.append("%d: %s cannot come" % [i, e.id])
			if places.has(r.place) and not taught:
				bad.append("%d: %s twice" % [i, r.place])
			if kinds.has(r.kind):
				bad.append("%d: kind %s twice" % [i, r.kind])
			places[r.place] = true
			kinds[r.kind] = true
			if not bent and not taught:
				if r.place == str(b.book().get("room", "")) and not (r.place == "old_quarter" and b._first_quarter()) and e.role != 0:
					bad.append("%d: %s again (slot %d)" % [i, r.place, s])
				if str(r.who) in last and e.role != 0:
					bad.append("%d: %s called a moment ago" % [i, r.who])
			if e.get("hot", false):
				hot += 1
				if s < 2 or not b.lamps_done(r.place):
					bad.append("%d: a hot line at %d" % [i, s])
			if r.table == "hats" and s < 2:
				bad.append("%d: a hat at %d" % [i, s])
			var h: int = b.heat_for(e.id)
			if r.kind != "odd" and not r.get("once", false) and h >= 1 and e.twists.is_empty() and r.table != "hats":
				bad.append("%d: %s heat %d and no twist" % [i, e.id, h])
			for t in e.twists:
				if not b.twist_fits(t, r):
					bad.append("%d: twist %s on %s" % [i, t, e.id])
		if s == 3:
			odd_one[1] += 1
			var fits: bool = all.any(func(r): return r.kind == "odd" and not str(r.who) in last and r.place != str(b.book().get("room", "")))
			if kinds.has("odd"):
				odd_one[0] += 1
			elif fits and list.size() == 3 and not list.any(func(e): return e.get("held", false)):
				bad.append("%d: one o'clock and nothing odd" % i)
		var e: Dictionary = list[rng.randi() % list.size()] if taste == 0 else list[mini(taste - 1, list.size() - 1)]
		var row: Dictionary = c.find(e.id)
		row["twists"] = e.twists
		c._count("taken")
		if rng.randf() < 0.1:
			b.lost(row, b.heat_for(e.id))
			c.book()["out"] = e.id
			if b.cards()[0].id != e.id:
				bad.append("%d: the one he has lost is not the first" % i)
			c.book().erase("out")
		var heat: int = b.heat_for(e.id)
		var known: Array = c.known(e.id)
		c._map("best")[e.id] = [int(known[0]) + 1, 1]
		c._count("won")
		b.note(row, heat)
	check(bad.is_empty(), "%s: no rule is broken in %d boards (%d: %s)" % [what, count, bad.size(), str(bad.slice(0, 4))])
	check(thin < count / 20, "%s: three cards nearly always (%d with less)" % [what, thin])
	var missing: Array = b.open_calls().filter(func(r): return not seen.has(r.id)).map(func(r): return r.id)
	check(not seen_all or missing.is_empty(), "%s: everybody calls sooner or later (%s)" % [what, str(missing)])
	print("NOTE %s: %d ids, one o'clock odd %d/%d, hot %d, thin %d" % [what, seen.size(), odd_one[0], odd_one[1], hot, thin])

func _stage(s: String, list: bool) -> void:
	await _city()
	GameState.flags.clear()
	for f in flags_until(s) + ["calls_told"]:
		GameState.set_flag(f)
	GameState.stage = s
	if list:
		GameState.set_flag("lamp_list")
	else:
		GameState.set_flag("lamp_list", false)
	for f in ["boss_duke", "boss_pikes", "boss_otto", "boss_jett"]:
		GameState.set_flag(f)

func _deal_young() -> void:
	await _stage("underline", false)
	GameState.set_flag("act4_done", false)
	await _deals("the first four districts", 2000, true)

func _deal_town() -> void:
	await _stage("a4_uptown", false)
	await _deals("seven districts", 2000, true)

func _deal_end() -> void:
	await _city()
	GameState.set_flag("boss_birdie")
	await _deals("from the first call to all the lamps", 2000, true)
	check(b.all_done(), "deal_end: all 24 lamps burn in the end")

func _deal_lamps() -> void:
	await _city()
	var n := 0
	while not b.all_done() and n < 400:          # somebody who always takes the first card
		var e: Dictionary = b.cards()[0]
		var row: Dictionary = c.find(e.id)
		c._count("taken")
		c._map("best")[e.id] = [int(c.known(e.id)[0]) + 1, 1]
		c._count("won")
		b.note(row, b.heat_for(e.id))
		n += 1
	check(b.all_done(), "deal_lamps: whoever takes the first card lights them all")
	check(n < 60, "deal_lamps: in fewer than sixty calls (%d)" % n)

func _deal_all() -> void:
	await _city()
	for p in CallBoard.OPEN:
		for i in [1, 2, 3]:
			GameState.set_flag("nc_%s_%d" % [p, i])
	c.book()["shows"] = 3
	await _deals("all the lamps burn", 2000, true)
	check(b.best_of("ironworks") == 10 or CallBoard.OPEN.keys().any(func(p): return b.best_of(p) == 10), "deal_all: a district reaches the red line")

# ---------------------------------------------------------------- the show
func _first() -> void:
	await _city("int_records", {"list": false})
	c.first_call()
	check(await until(func(): return c.state == "call", 900), "first: it starts at once, without a box")
	check(c.row.id == "nc_oq_first" and c.long == int(70 * 60 * 1.2) and c.row.twists.is_empty(), "first: her four men, seventy seconds and a little")
	await _win()
	check(w.top_menu().data.go[1] == "board" and not w.top_menu().data.has("more"), "first: the sheet leads to the board")
	await _ends("go")
	check(await _open(), "first: the board opens for the first time")
	var m: CardBoard = w.top_menu()
	check(m.data.cards.map(func(x): return x.id) == ["nc_oq_suds", "nc_oq_ball"], "first: the laundry and the ball court")
	await snap("board_first")
	await _choose("nc_oq_suds")
	check(await _ride(), "first: he is on his way")
	await _win()
	check(str(w.top_menu().data.go[2]) == str(c.find("nc_oq_ball").card), "first: the ball court lies on the button already")
	await _ends("more")
	check(await _open(), "first: the other lines")
	m = w.top_menu()
	check(m.data.cards.size() == 3 and m.data.cards[0].id == "nc_oq_ball" and m.data.cards[0].state == "call holding" and m.data.cards[1].id == "nc_cm_anchor",
		"first: still holding, and the anchor (%s)" % str(m.data.cards.map(func(x): return x.id)))
	await _choose("nc_oq_ball")
	await _ride()
	await _win()
	check(GameState.has_flag("nc_old_quarter_1") and not After.lamps.burns("nc_old_quarter_1"), "first: two won there; nobody says lamp before the list")
	var ids: Array = b.cards().map(func(e): return e.id)
	check(ids.size() == 3 and ids[2] == "nc_odd_cat", "first: at one o'clock a cat (%s)" % str(ids))
	check(b.slot() == 3 and str(c.book().strip) != "", "first: 1:00, and somebody has managed without him")
	await _ends("stay")
	await until(func(): return After.job == null and not w.transitioning, 600)
	await frames(40)
	GameState.stage = "underline"
	c.book()["cards"] = []
	check(b.cards().any(func(e): return e.id == "nc_odd_window"), "first: while she sits on the roof herself it is a man without his window")
	GameState.stage = "epilogue"
	tidy("first")

## A whole night: nine calls by the button of the sheet.
func _show() -> void:
	await _city()
	c.book()["shows"] = 1
	var xp: int = GameState.xp_needed(GameState.level)
	c.open_board()
	check(await _open(), "show: the board")
	await _choose(b.cards()[0].id)
	for i in 9:
		check(await _ride(), "show: call %d" % (i + 1))
		check(b.slot() == i, "show: the clock says %s" % CallBoard.CLOCK[i])
		await _win()
		await _boxes()
		if i < 8:
			await _ends("go")
	check(b._int("shows") == 2 and b.slot() == 0 and xp > 0, "show: three o'clock, and it starts again at midnight")
	check(w.top_menu().data.get("rows", []).size() == 2, "show: LAST CALL and the sign-off stand on the sheet")
	auto_dialogue = false
	await _ends("stay")
	check(await until(func(): return w.dialogue_active(), 300), "show: she says good night")
	auto_dialogue = true
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("show")

func _signoff() -> void:
	await _city()
	c.book().merge({"shows": 1, "slot": 8, "won": 8, "taken": 8}, true)
	var id := "nc_cm_fong"
	c.book()["cards"] = [{"id": id, "role": 0, "hot": false, "twists": []}, {"id": "nc_iy_shift", "role": 1, "hot": false, "twists": []}]
	var plain: int = Pay.xp(c.minutes(c.find(id)), 0)
	c.open_board()
	await _open()
	check(w.top_menu().data.cards.all(func(x): return x.get("blank", false) or x.state == "call last"), "signoff: LAST CALL stands on the cards")
	await snap("board_last")
	await _choose(id)
	await _ride()
	await _win()
	await frames(20)
	var d: Dictionary = w.top_menu().data
	check(d.xp[0] == Pay.xp(c.minutes(c.find(id)), 0, 1.5) + Pay.xp(3.0) and plain > 0, "signoff: half as much again, and 15 percent of the bar (%s)" % str(d.xp))
	await frames(150)
	await snap("sheet_signoff")
	auto_dialogue = false
	await _ends("go")
	check(await until(func(): return w.dialogue_active(), 300), "signoff: her words first")
	check(b.slot() == 0 and c.state == "over", "signoff: on the dark street")
	await snap("closing")
	auto_dialogue = true
	check(await _ride(), "signoff: and the first call of the next night")
	check(b.slot() == 0, "signoff: at midnight")
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("signoff")

func _losses() -> void:
	await _city()
	for i in [1, 2, 3]:
		GameState.set_flag("nc_ironworks_%d" % i)
	c.book().merge({"shows": 1, "slot": 4, "won": 13, "taken": 13, "heat": {"ironworks": 5}}, true)
	c.book()["cards"] = [{"id": "nc_cm_fong", "role": 0, "hot": false, "twists": []}, {"id": "nc_iy_shift", "role": 2, "hot": true, "twists": ["rain", "shy", "big"]}]
	check(b.heat_for("nc_iy_shift") == 7, "losses: the hot line is two steps hotter")
	c.take("nc_iy_shift", 7)
	await _ride()
	check(c.heat == 7 and c.row.hot and c.row.twists.size() == 3, "losses: it is played like that")
	await floor_him()
	check(await until(func(): return w.top_menu() is ResultSheet, 900), "losses: the line went dead")
	check(b.heat_of("ironworks") == 3 and b.slot() == 4, "losses: two steps cooler, and the clock stands")
	await _ends("go")
	await _ride()
	check(c.heat == 6, "losses: again, one step lower")
	await floor_him()
	await until(func(): return w.top_menu() is ResultSheet, 900)
	check(not b.cards().any(func(e): return e.get("hot", false)), "losses: twice in a row, and nobody offers the hot line")
	await _ends("stay")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	check(b.cards()[0].id == "nc_iy_shift", "losses: it is still the first card")
	god = true
	tidy("losses")

## The game is closed in the middle of a call.
func _middle() -> void:
	await _city()
	c.book()["shows"] = 1
	c.open_board()
	await _open()
	var ids: Array = b.cards().map(func(e): return e.id)
	var last: String = ids[-1]
	await _choose(last)
	await _ride()
	await close_and_load()
	await frames(60)
	c = After.parts.calls
	b = c.board
	var now: Array = b.cards().map(func(e): return e.id)
	check(now[0] == last, "middle: the call he had taken is the first card (%s, %s)" % [last, str(now)])
	ids.sort()
	now.sort()
	check(ids == now, "middle: and the others lie there as before")
	check(After.job == null and not GameState.night, "middle: he stands in the street by day")
	tidy("middle")

func _wrong() -> void:
	await _city()
	c.open_board()
	await _open()
	var m: Control = w.top_menu()
	c.open_board()
	await frames(10)
	check(w.menus.size() == 1 and w.top_menu() == m, "wrong: the board opens once")
	await _choose("")
	check(w.top_menu() == null and After.job == null, "wrong: closed, and nothing has happened")
	var before: Array = b.cards().map(func(e): return e.id)
	c.open_board()
	await _open()
	w.close_all_menus()                             # somebody else takes the menus away
	await frames(6)
	c.open_board()
	check(await _open() and b.cards().map(func(e): return e.id) == before, "wrong: it opens again with the same cards")
	await _choose("")
	await frames(10)
	c.take("nc_cm_fong")
	await _ride()
	c.open_board()
	await frames(10)
	check(true, "wrong: in the middle of a call")
	if w.top_menu() is CardBoard:
		await _choose("")
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("wrong")

## A save that knows one district, and all of its calls but one have been cut.
func _young() -> void:
	await _city()
	GameState.visited.clear()
	for r in ["oq_kettle", "oq_brickrow", "oq_chainlot"]:
		GameState.visited[r] = true
	c.book()["shows"] = 1
	check(b.cards().size() >= 1, "young: one district, and somebody calls")
	for i in 30:
		var e: Dictionary = b.cards()[0]
		c._count("taken")
		c._count("won")
		c._map("best")[e.id] = [int(c.known(e.id)[0]) + 1, 1]
		b.note(c.find(e.id), 0)
		if b.cards().is_empty():
			check(false, "young: the board is empty after %d" % i)
			return
	check(true, "young: thirty calls later still")
	c.scripts = {}                                  # nothing is written yet but CLEAR THE CORNER
	c.book()["cards"] = []
	check(b.cards().all(func(e): return c.script_of(c.find(e.id)) != ""), "young: only what can be played is dealt")
	GameState.visited.clear()
	c.book()["cards"] = []
	check(b.cards().is_empty() and b.headline() == "", "young: nobody at all")
	var s := _story_dummy()                         # (after thirty calls the real one would have the man who says nothing on line three)
	s.silent = "ah_test_line"
	c.open_board()
	check(await _open() and w.top_menu().data.cards.map(func(e): return e.id) == ["line3"], "young: nobody but line three: his card alone")
	await _choose("")
	s.silent = ""
	c.open_board()
	check(await until(func(): return w.dialogue_active(), 120), "young: nobody there either: then she says so")
	await _boxes()
	await frames(30)
	_story_back(s)
	tidy("young")

func _ngplus() -> void:
	await _city()
	c.book().merge({"shows": 4, "slot": 5, "won": 41, "taken": 44}, true)
	b.cards()
	GameState.flags.clear()
	for f in flags_until("underline"):
		GameState.set_flag(f)
	GameState.stage = "underline"
	check(b.closed() == "shut" and b.pause_card().is_empty(), "ngplus: shut until she tells it again")
	GameState.set_flag("calls_told")
	var list: Array = b.cards()
	check(not list.is_empty() and list.all(func(e): return b.can_come(c.find(e.id))), "ngplus: only districts that are open again")
	check(b.slot() == 5 and b._int("shows") == 4, "ngplus: the show goes on")
	c.first_call()
	await until(func(): return c.state == "call" or w.top_menu() is CardBoard, 900)
	check(c.state != "" or w.top_menu() is CardBoard, "ngplus: the telephone scene leads somewhere")

# ---------------------------------------------------------------- the ways to it
func _ways() -> void:
	await _city("oq_kettle", {"lamps": 5})
	await w.change_room("int_records", "x:226")
	put(235, 250)
	await frames(20)
	use("switchboard")
	check(await _open(), "ways: the switchboard in the shop")
	await snap("board_shop")
	await _choose("lamps")
	check(await until(func(): return w.top_menu() is LampMenu, 200), "ways: LAMPS opens the map")
	w.top_menu().close()
	check(await _open(), "ways: and back to the board")
	await _choose("")
	await frames(20)
	var card: Dictionary = c.pause_card()
	check(not card.off and "12:00" in card.sub, "ways: the pause menu")
	w.open_pause()
	await frames(10)
	card.do.call()
	check(await _open(), "ways: from the pause menu")
	await _choose("")
	await frames(20)
	w.push_menu(MapMenu.new())
	await frames(20)
	check(w.top_menu() is MapMenu, "ways: the city map")
	await snap("city_map")
	w.close_all_menus()
	await frames(20)
	c.book()["room"] = "ironworks"
	var way: Dictionary = c.lamp_way(After.lamps.lamp("nc_ironworks_2"))
	check(way.has("do"), "ways: the lamp map knows a way")
	After.lamps.open_map()
	await until(func(): return w.top_menu() is LampMenu, 200)
	way.do.call()
	check(await _open(), "ways: from the lamp map")
	check(w.top_menu().data.cards[0].id == "nc_iy_key", "ways: with that district's own call first (%s)" % w.top_menu().data.cards[0].id)
	await _choose("")
	await frames(20)
	GameState.set_flag("boss_birdie", false)
	var beaten: Dictionary = GameState.bosses.duplicate()
	GameState.bosses.erase("birdie")
	check(c.lamp_way(After.lamps.lamp("nc_boardwalk_1")).is_empty(), "ways: none into a district that is still shut")
	GameState.bosses = beaten
	GameState.set_flag("boss_birdie")
	tidy("ways")

func _closed() -> void:
	await _city()
	await w.change_room("int_records", "south")       # with calls_told: otherwise her telephone scene would begin here
	for s in CallBoard.AWAY:
		GameState.stage = s
		check(b.closed() == "cup" and c.pause_card().off and c.pause_card().sub == "BACK TOMORROW. T.", "closed: a paper cup in %s" % s)
	c.open_board()
	check(await until(func(): return w.dialogue_active(), 120), "closed: what stands on it")
	await _boxes()
	GameState.stage = "tess_raid"
	check(b.closed() == "shut", "closed: the raid")
	GameState.stage = "a4_date"
	check(b.closed() == "quiet", "closed: an evening for something else")
	c.open_board()
	check(await until(func(): return w.dialogue_active(), 120), "closed: she leaves them dark")
	await _boxes()
	GameState.stage = "epilogue"
	await frames(30)
	check(b.closed() == "", "closed: open again")
	var r: Dictionary = Content.rooms.int_records
	check(r.props.any(func(p): return p.get("talk", "") == "paper_cup") and Content.rooms.oq_roof.props.any(func(p): return p.get("talk", "") == "switchboard"),
		"closed: the cup in the shop and the board on the roof")
	tidy("closed")

func _nudge() -> void:
	await _city()
	await quiet_moment()
	c._nudge_t = 5380
	check(await until(func(): return c._nudged.has("oq_kettle"), 400), "nudge: after ninety quiet seconds")
	await frames(40)
	await snap("nudge")
	check(c._slip_t > 0 and c._nudges.size() == 1, "nudge: the light of the lines blinks")
	c._nudge_t = 5400
	await frames(130)
	check(c._nudges.size() == 1, "nudge: once in a street")
	c.nudge("a")
	c.nudge("b")
	c.nudge("c")
	check(c._nudges.size() == 2, "nudge: twice in an hour")
	check(await until(func(): return c._slip_t == 0, 900), "nudge: the light goes out")
	await frames(5)
	tidy("nudge")
	c._slip_t = 400
	w.queue_free()
	for i in 4:
		await get_tree().physics_frame
	check(c._slip_t == 0, "nudge: whoever leaves for the title takes the light with him")

func _story_dummy() -> Node:
	var s: AfterPart = load("res://tests/after_dummy_story.gd").new()
	s.name = "story"
	After.add_child(s)
	After.parts["story_was"] = After.parts.story
	After.parts["story"] = s
	return s

func _story_back(s: Node) -> void:
	After.parts["story"] = After.parts.story_was
	After.parts.erase("story_was")
	s.queue_free()

## A moment with Tess is due: by way of the shop, and then the call he has tapped.
func _moment() -> void:
	await _city()
	var s := _story_dummy()
	c.book().merge({"shows": 1, "won": 4, "taken": 4}, true)
	s.moment = "ah_test_moment"
	c.take("nc_cm_fong")
	check(await _ride(), "moment: he arrives")
	check(s.told == [["moment", "int_records", false]], "moment: by way of the shop, and not by night (%s)" % str(s.told))
	check(room().room_id == "cm_gate" and c.row.id == "nc_cm_fong" and GameState.night, "moment: the card he tapped")
	s.moment = "ah_test_moment"
	await _win()
	await _ends("go")
	await _ride()
	check(s.told.size() == 1, "moment: never two within three calls")
	c.book()["moment"] = -3
	c.row["id"] = "nc_odd_glove"
	check(c._moment() == "", "moment: not right after the lady with one glove")
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	_story_back(s)
	tidy("moment")

func _line3() -> void:
	await _city()
	var s := _story_dummy()
	s.silent = "ah_test_line"
	c.book().merge({"shows": 1, "won": 4, "taken": 4}, true)
	c.open_board()
	await _open()
	check(w.top_menu().data.cards.size() == 4, "line3: a card without words")
	await snap("board_line3")
	await _choose("line3")
	check(await until(func(): return s.told.size() == 1, 900), "line3: somebody who says nothing")
	check(s.told[0][1] == "int_records", "line3: at the booth")
	check(await _open(), "line3: and then the board as before")
	check(w.top_menu().data.cards.size() == 3, "line3: he has hung up")
	await _choose("")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	_story_back(s)
	tidy("line3")

# ---------------------------------------------------------------- the lamp
func _lamp_here() -> void:
	await _city()
	c.book().merge({"shows": 1, "at": {"canal_market": 1}}, true)
	c.take("nc_cm_fong")
	await _ride()
	var there: Array = After.lamps.lamp("nc_canal_market_1")["in"]
	await put(float(there[1]) - 10.0, 262.0)          # right before the place
	c.kind.says = "won"
	check(await until(func(): return w.hud.hush and c.state == "over", 300), "lamp_here: the scene")
	var t0 := Engine.get_physics_frames()
	await frames(70)
	check(room().find_npc("keeper_nc_canal_market_1") != null and room().cutscene, "lamp_here: Mr. Fong has walked in")
	var signs: Node2D = room().find_npc("keeper_nc_canal_market_1")
	check(signs != null and absf(signs.position.x - nico().position.x) > 44.0 and nico().scripted_anim == "", "lamp_here: and Nico has made room for him (%s, %s)" % [signs.position if signs else null, nico().position])
	await snap("lamp_sign")
	await frames(110)
	await snap("lamp_on")
	check(await until(func(): return w.top_menu() is ResultSheet, 400), "lamp_here: then the sheet")
	var took := Engine.get_physics_frames() - t0
	check(took >= 225 and took < 290, "lamp_here: four seconds (%d)" % took)
	check(w.top_menu().data.lamps == ["nc_canal_market_1"], "lamp_here: with the lamp on it")
	await _ends("stay")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	check(After.lamps.burns("nc_canal_market_1") and room().find_npc("keeper_nc_canal_market_1") == null, "lamp_here: it burns, and he has gone in")
	tidy("lamp_here")

func _lamp_there() -> void:
	await _city()
	c.book().merge({"shows": 1, "at": {"ironworks": 1}}, true)
	c.take("nc_iy_shift")
	await _ride()
	c.kind.says = "won"
	check(await until(func(): return w.hud.hush and room() != null and room().room_id == "iy_spur", 600), "lamp_there: another street")
	check(GameState.night and room().has_meta("night") and room().closed, "lamp_there: by night as well")
	for i in 6:                                     # a thumb that is still punching ends nothing
		await tap("punch", 3)
		await frames(6)
	await frames(30)
	check(w.top_menu() == null and room().cutscene, "lamp_there: the last blows do not tap it away")
	await snap("lamp_there")
	await frames(24)
	await tap("kick", 3)
	check(await until(func(): return w.top_menu() is ResultSheet, 30), "lamp_there: a tap ends it")
	check(w.top_menu().data.lamps == ["nc_ironworks_1"], "lamp_there: the sheet has the lamp on it (%s)" % [w.top_menu().data.lamps])
	await _ends("go")
	check(await _ride(), "lamp_there: and on to the next one")
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("lamp_there")

## The black has just gone from the street with the lamp, and the scene has not begun: whoever pauses here cannot hang up a call he has won.
func _lamp_pause() -> void:
	await _city()
	c.book().merge({"shows": 1, "at": {"ironworks": 1}}, true)
	c.take("nc_iy_shift")
	await _ride()
	check(c.quit_word() != "", "lamp_pause: in the call he may hang up")
	var tickets: int = Pay.have()
	c.kind.says = "won"
	check(await until(func(): return room() != null and room().room_id == "iy_spur" and w.can_open_menu(), 900), "lamp_pause: there is such a moment")
	check(c.state == "lamp" and c.quit_word() == "", "lamp_pause: he cannot hang up any more (%s)" % c.quit_word())
	w.open_pause()
	await frames(20)
	w.close_all_menus()
	check(await until(func(): return w.top_menu() is ResultSheet, 600), "lamp_pause: the sheet comes all the same")
	check(w.top_menu().data.lamps == ["nc_ironworks_1"] and Pay.have() == tickets + 3 + int(w.top_menu().data.tickets), "lamp_pause: paid once (%d, then %d)" % [tickets, Pay.have()])
	await _ends("stay")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(300)
	check(After.lamps.burns("nc_ironworks_1") and Pay.have() == tickets + 3 + 3, "lamp_pause: and not a second time")
	tidy("lamp_pause")

## The baby has slept through it: its father says so out of his window, over his head and not before his face.
func _father() -> void:
	await _city()
	c.book().merge({"shows": 1, "won": 3, "taken": 3}, true)
	GameState.set_flag("lamp_list", false)
	_deal_it("nc_cm_fong", ["sleepers"])
	c.take("nc_cm_fong")
	await _ride()
	c.kind.says = "won"
	await until(func(): return c.state == "over", 60)
	var said: Array = room().bubbles.filter(func(q): return is_instance_valid(q) and q.spot != Vector2.INF)
	check(said.size() == 1 and said[0].pane > 0.0, "father: he speaks from his window (%d)" % said.size())
	await frames(30)
	await snap("father")
	await _done("father")

func _rhythm() -> void:
	await _city()
	c.book()["shows"] = 1
	c.open_board()
	await _open()
	var id: String = b.cards()[0].id
	var t0 := Engine.get_physics_frames()
	await _choose(id)
	while c.state != "call" and Engine.get_physics_frames() - t0 < 900:
		if w.dialogue_active():
			await tap("punch", 2)
		await frames(2)
	await until(func(): return nico().control_enabled and not w.transitioning, 200)
	var a := Engine.get_physics_frames() - t0
	check(a <= 540, "rhythm: from the tap to the street %d ticks" % a)
	GameState.set_flag("lamp_list", false)
	t0 = Engine.get_physics_frames()
	c.kind.says = "won"
	await until(func(): return w.top_menu() is ResultSheet, 400)
	var s := Engine.get_physics_frames() - t0
	check(s <= 105, "rhythm: from the last blow to NEXT CALL %d ticks" % s)
	await _ends("stay")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("rhythm")

# ---------------------------------------------------------------- twists, over CLEAR THE CORNER
const CORNER := {"old_quarter": "nc_oq_ball", "canal_market": "nc_iy_shift"}

func _with(list: Array, id: String = "nc_oq_ball", opts: Dictionary = {}) -> CallKind:
	await _city(str(opts.get("from", "oq_kettle")), opts, true)
	c.book().merge({"shows": 1, "won": 3, "taken": 3, "met": {"clear": 4}}, true)
	GameState.set_flag("lamp_list", false)
	_deal_it(id, list)
	return await ring(id, int(opts.get("heat", 0)))

func _deal_it(id: String, list: Array) -> void:
	c.book()["cards"] = [{"id": id, "role": 0, "hot": false, "twists": list}]

func _punch(what: String, button: String = "punch") -> void:
	var t0 := Engine.get_physics_frames()
	check(await brawl(button, func(): return c.state == "over", 9000), "%s: %s alone wins it" % [what, button.to_upper()])
	if c.state == "call":                           # who is still there, and where
		print("NOTE he stands at %s, street %s to %s: %s" % [nico().position, room().edge_west(), room().edge_east(), str(c.kind.standing().map(func(e):
			return [e.arche_id, e.position.round(), e.state, e.hp, e.hold, e.frozen, e.leaving, e.get_meta("fish", 0)]))])
	print("NOTE %s: %s takes %.0f s" % [what, button.to_upper(), (Engine.get_physics_frames() - t0) / 60.0])

func _done(what: String) -> void:
	await until(func(): return w.top_menu() is ResultSheet, 900)
	await _ends("stay")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy(what)

func _rain() -> void:
	await _with(["rain"])
	check(room().rain != null, "rain: it rains")
	await frames(60)
	await snap("rain")
	await _punch("rain")
	await _done("rain")

func _tess() -> void:
	var k := await _with(["tess"])
	check(room().batter != null and room().find_npc("tess") != null, "tess: she is there with her bat")
	check(c.long >= 240 * 60 and room().pickups.size() >= 4, "tess: a long record, and things to throw")
	await frames(40)
	await snap("tess")
	check(k != null, "tess: runs")
	await _punch("tess")
	await _done("tess")

func _sleepers() -> void:
	await _with(["sleepers"], "nc_iy_shift")
	_deal_it("nc_iy_shift", ["sleepers"])
	await _punch("sleepers")
	check(not c.twists.awake, "sleepers: nobody has thrown anything")
	await _done("sleepers")

func _baby() -> void:
	var k := await _with(["sleepers"], "nc_cm_fong")
	c.scripts["shutter"] = "res://scripts/after/call_clear.gd"
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	_deal_it("nc_cm_fong", ["sleepers"])
	c.book()["out"] = ""
	k = await ring("nc_cm_fong")
	for i in 5:
		check(not c.twists.awake and c.bells()[1][1] == 1, "baby: asleep after %d" % i)
		room().trick.emit("thrown", k.standing()[0], "hit", false)
		await frames(40)
		if i == 2:
			await snap("sleepers")
	check(c.twists.awake and c.bells()[1][1] == 0, "baby: the fifth noise wakes it, and the bell is gone")
	await snap("baby")
	await _punch("baby", "kick")
	await _done("baby")

func _shy() -> void:
	await _with(["shy"])
	var s: Enemy = c.twists.shy
	check(s != null and not s in c.kind.men, "shy: one stands aside, and does not count")
	await frames(60)
	await snap("shy")
	for i in 5000:                                  # a player who leaves him alone
		if c.state == "over":
			break
		var near: Array = c.kind.standing()
		if near.is_empty():
			await frames(6)
			continue
		near[0].hp = 0
		near[0].take_damage_and_react(nico(), {"knockdown": true}, 1.0, 1, false)
		await frames(20)
	var cash: int = GameState.cash
	check(c.state == "over" and cash > 0, "shy: over without him")
	await frames(30)
	check(not is_instance_valid(s) or s.leaving != 0 or s.team == Actor.TEAM_NEUTRAL, "shy: he goes home")
	await _done("shy")

func _shyhit() -> void:
	await _with(["shy"])
	var s: Enemy = c.twists.shy
	nico().position = s.position - Vector2(24, 0)
	nico().facing = 1
	await tap("punch", 3)
	await frames(16)
	check(s.leaving != 0 and c.twists.shy == null, "shyhit: Ow. Fair.")
	check(c.kind.down() == 0, "shyhit: and nobody has counted him")
	await _punch("shyhit")
	await _done("shyhit")

func _big() -> void:
	await _with(["big"])
	var tall: Array = c.kind.men.filter(func(e): return e.scale.x > 1.05)
	check(tall.size() == 1 and tall[0].arche_id == "heavy", "big: one of them is a wardrobe")
	await frames(40)
	await snap("big")
	await _punch("big")
	check(c.kind == null or c.kind.men.filter(func(e): return is_instance_valid(e) and e.scale.x > 1.05).size() <= 1, "big: only one")
	await _done("big")

func _window() -> void:
	var k := await _with(["window"], "nc_cm_fong")
	c.scripts["shutter"] = "res://scripts/after/call_clear.gd"
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	_deal_it("nc_cm_fong", ["window"])
	k = await ring("nc_cm_fong")
	check(c.twists.panes != null and c.twists.panes.list.size() >= 4, "window: they stand at their windows")
	nico().hp = 40
	for i in 5:
		room().trick.emit("punch_a", k.standing()[0], "hit", false)
	check(room().pickups.any(func(p): return p.kind == "heal"), "window: five in a row, and somebody throws a bun")
	await frames(26)
	await snap("window")
	await _punch("window")
	await _done("window")

func _friend() -> void:
	await _with(["friend"])
	check(await until(func(): return not c.twists.friends.is_empty(), 200), "friend: Duke heard it on the radio")
	await frames(70)
	await snap("friend")
	c.twists._friend_t = 5
	await frames(20)
	check(c.twists.friends.is_empty(), "friend: his break is over")
	check(await until(func(): return not room().actors.any(func(a): return a is Enemy and a.ally), 900), "friend: he has gone")
	await _punch("friend")
	await _done("friend")

func _price() -> void:
	await _with(["friend"], "nc_fr_dog")
	check(await until(func(): return not c.twists.friends.is_empty(), 200), "price: Officer Price, off duty")
	c.twists._friend_t = 1052
	c.kind.standing()[0].position = c.twists.friends[0][0].position + Vector2(60, 10)
	c.kind.notice()
	check(await until(func(): return c.kind.men.any(func(e): return e.has_meta("whistled")), 200), "price: she whistles, and they stand still")
	await frames(80)
	check(not c.kind.men.any(func(e): return e.has_meta("whistled")), "price: for a second")
	await _punch("price")
	await _done("price")

func _heat5() -> void:
	await _with([], "nc_oq_ball", {"heat": 5})
	c.twists.clock = 590
	check(await until(func(): return not c.twists.friends.is_empty(), 300), "heat5: not on his street")
	c.twists._friend_t = 1
	await frames(20)
	c.twists.clock = 2000
	await frames(30)
	check(c.twists.friends.is_empty(), "heat5: once in a call")
	await _punch("heat5", "kick")
	await _done("heat5")
	await _with([], "nc_oq_ball", {"heat": 10})
	check(c.kind.form() == "B" and c.long < 110 * 60, "heat5: the red line: a shorter record")
	await _punch("heat10")
	await _done("heat10")

func _whistle() -> void:
	await _with([])
	After.prizes.give("brass_whistle")
	nico().hp = int(GameState.max_hp() * 0.2)
	check(await until(func(): return not c.twists.friends.is_empty(), 60), "whistle: somebody hears")
	c.twists._friend_t = 1
	await frames(20)
	nico().hp = int(GameState.max_hp() * 0.2)
	await frames(60)
	check(c.twists.friends.is_empty(), "whistle: once in a show")
	c.book()["shows"] = int(c.book().shows) + 1
	check(c.twists._whistle_left(), "whistle: and again in the next one")
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("whistle")

func _tuna() -> void:
	await _city("oq_kettle", {}, true)
	After.prizes.give("tuna")
	c.book().merge({"shows": 1}, true)
	await ring("nc_oq_ball")
	var fish: Array = room().pickups.filter(func(p): return p.weapon_id == "tuna")
	check(fish.size() == 1 and fish[0].position.distance_to(nico().position) < 60.0, "tuna: Brenda lies at the stop")
	nico().equip_weapon("tuna")
	room().remove_pickup(fish[0])
	await frames(20)
	await snap("tuna")
	await _punch("tuna")
	await _done("tuna")

## The street does something itself: it happens, it harms him and them, and PUNCH alone still wins.
func _ground(what: String, id: String) -> void:
	await _with(["street"], id)
	if not c.kind is CallKind:
		check(false, what + ": begins")
		return
	check(c.twists._here(), what + ": it is this street")

func _strip(what: String, id: String) -> void:
	await _ground(what, id)
	c.twists._next = 0
	if c.twists._hazard().has("look"):               # what drives through is unpacked behind the curtain
		for pic in {"bus": ["night_bus"], "cart": ["yard_cart"], "cab": ["night_cab", "night_cab_l"]}[c.twists._hazard().look]:
			check(Ahead._held.get("thing:" + pic) != null, "%s: %s is there before it comes" % [what, pic])
	check(await until(func(): return not room().lane_hazards.is_empty(), 60), what + ": it warns")
	var h: LaneHazard = room().lane_hazards[0]
	check(h.warn >= (48 if h.is_ring else 70), what + ": long enough (%d)" % h.warn)
	god = false
	var e: Enemy = c.kind.standing()[0]
	var hp := [e.hp, nico().hp]
	for i in h.warn - 20:
		await get_tree().physics_frame
	await snap(what)
	while is_instance_valid(h) and not h.over_now:
		if h.holds(e) or h.front > 0.0:
			pass
		e.position = room().clamp_ground(Vector2(h.position.x if h.front <= 0.0 else h.front_x(), h.position.y))
		nico().position = room().clamp_ground(Vector2(h.position.x if h.front <= 0.0 else h.front_x(), h.position.y))
		await get_tree().physics_frame
	check(h == null or not is_instance_valid(h) or (e in h.caught and nico() in h.caught), what + ": it takes both of them along")
	check(nico().hp <= hp[1] and (not is_instance_valid(e) or e.hp <= hp[0]), what + ": and hurts")
	nico().hp = GameState.max_hp()
	god = true
	await _punch(what)
	await _done(what)

func _bus() -> void:
	await _strip2("bus", "nc_oq_suds", "shutter")

func _cart() -> void:
	await _strip("cart", "nc_iy_shift")

func _cab() -> void:
	await _strip2("cab", "nc_nm_daughter", "paint")

func _pipes() -> void:
	await _strip("pipes", "nc_ul_barber")

func _gate() -> void:
	await _strip2("gate", "nc_fr_wall", "paint")

func _jets() -> void:
	await _strip2("jets", "nc_up_swan", "carry")

## A call whose kind is not written yet is played as a corner to be cleared.
func _strip2(what: String, id: String, kind: String) -> void:
	_as_corner = kind
	await _strip(what, id)
	_as_corner = ""

var _as_corner := ""
func ring(id: String, heat: int = 0) -> CallKind:
	if _as_corner != "":
		c.scripts[_as_corner] = "res://scripts/after/call_clear.gd"
	return await super.ring(id, heat)

func _fish() -> void:
	_as_corner = "shutter"
	await _ground("fish", "nc_cm_fong")
	_as_corner = ""
	var f: CallTwists.Fish = c.twists._fish
	check(f != null and f.spots.size() == 3, "fish: three wet places")
	await snap("fish")
	nico().position = f.spots[0]
	await frames(10)
	check(not nico().has_meta("fish") or int(nico().get_meta("fish")) == 0, "fish: standing is safe")
	nico().position = f.spots[0] - Vector2(80, 0)
	var x := nico().position.x
	nico().always_run = true
	steer(Vector2.RIGHT)
	check(await until(func(): return int(nico().get_meta("fish", 0)) > 0, 120), "fish: running is not")
	steer(Vector2.ZERO)
	nico().always_run = false
	await frames(40)
	check(nico().position.x > x + 100.0, "fish: a long way")
	await _punch("fish")
	await _done("fish")

func _tide() -> void:
	_as_corner = "carry"
	await _ground("tide", "nc_bw_lobster")
	_as_corner = ""
	check(c.twists._tide != null, "tide: the sea is there")
	c.twists._tide.come_in()
	await frames(80)
	await snap("tide")
	await _punch("tide")
	await _done("tide")

## Whoever does nothing: it ends, or somebody comes to him; and he goes down and gives up with everything at once.
func _still() -> void:
	await _with(["rain", "shy", "street"], "nc_iy_shift", {"heat": 4})
	god = false
	check(await until(func(): return w.top_menu() is ResultSheet, 9000), "still: they come to him")
	god = true
	await _ends("go")
	check(await until(func(): return c.state == "call", 900), "still: again")
	check(c.row.twists.size() == 3, "still: the same night as before")
	await frames(60)
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("still")

func _fall() -> void:
	await _with(["tess", "big"], "nc_oq_ball", {"heat": 3})
	await floor_him()
	check(await until(func(): return w.top_menu() is ResultSheet, 900), "fall: the line went dead")
	god = true
	await _ends("stay")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	check(room().batter == null and room().find_npc("keeper") == null, "fall: she has gone home")
	tidy("fall")
	await _with(["friend", "window", "rain"], "nc_oq_ball")
	await until(func(): return not c.twists.friends.is_empty(), 200)
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	check(not room().actors.any(func(a): return a is Enemy and a.ally), "fall: no friend is left behind")
	tidy("fall, given up")

## Only for the photographs: a board late in the game with everything on it.
func _looks() -> void:
	await _city("oq_kettle", {"lamps": 40})
	for p in ["ironworks", "neon_mile"]:
		for i in [1, 2, 3]:
			GameState.set_flag("nc_%s_%d" % [p, i])
	c.book().merge({"shows": 2, "slot": 5, "won": 23, "taken": 25, "heat": {"ironworks": 8, "neon_mile": 3}, "top": {"ironworks": 9, "neon_mile": 4},
		"at": {"canal_market": 1}, "strip": str(c.find("nc_oq_suds").gone)}, true)
	c.book()["cards"] = [{"id": "nc_cm_clock", "role": 0, "hot": false, "twists": ["sleepers"]}, {"id": "nc_nm_daughter", "role": 1, "hot": false, "twists": ["street"], "held": true},
		{"id": "nc_iy_shift", "role": 2, "hot": true, "twists": ["rain", "tess", "big"]}]
	c.open_board()
	check(await _open(), "looks: the board")
	await snap("board_late")
	await _choose("")
	await frames(20)
	w.open_pause()
	await frames(10)
	await snap("pause")
	w.close_all_menus()
	await frames(20)
	tidy("looks")

## Only for the photographs: every window of own.panes, lit, on its house.
func _panes() -> void:
	await _city()
	for id in c.own().panes:
		await w.change_room(id, "x:300")
		var p := CallTwists.Panes.new()
		p.z_index = -13
		for at in c.own().panes[id]:
			check(at[0] > 0.0 and at[0] < room().width, "panes: a window in %s" % id)
			check(CallTwists.Panes.home(Vector2(at[0], at[1]))[0] == "pane_" + id, "panes: somebody lives there, %s %s" % [id, at])
			p.list.append({"at": Vector2(at[0], at[1]), "on": true, "head": true, "t": 0.0})
		room().add_child(p)
		for i in 2:
			put(330.0 + 620.0 * i, 290.0)
			await frames(150)
			print("NOTE panes %s_%d cam %.0f of %.0f" % [id, i, room().cam_left(), room().width])
			await snap("panes_%s_%d" % [id, i])

## A chase goes through three streets: who has company keeps it round the corner, and the one who only came for the ride still leaves something.
func _streets() -> void:
	await _city("oq_kettle", {}, true)
	c.scripts = {}                                  # the real chase
	c.book().merge({"shows": 1, "won": 3, "taken": 3}, true)
	GameState.set_flag("lamp_list", false)
	_deal_it("nc_oq_tuba", ["friend", "shy"])
	var k: CallKind = await ring("nc_oq_tuba")
	check(await until(func(): return not c.twists.friends.is_empty(), 200), "streets: Duke comes along")
	var before: int = GameState.cash
	k.thief.position.x = k.x1 - 30.0
	await until(func(): return k.mode == "gone", 300)
	nico().position.x = k.x1 - 40.0
	check(await until(func(): return c.state == "call" and k.leg == 1, 600), "streets: round the corner")
	check(await until(func(): return not c.twists.friends.is_empty(), 200), "streets: and Duke with him")
	check(c.twists._friend_t < 2400, "streets: his break is no longer than before (%d)" % c.twists._friend_t)
	k.holds = 3
	check(await until(func(): return c.state == "over", 200), "streets: got him")
	check(GameState.cash >= before + 20, "streets: the other one has left his twenty dollars")
	await _done("streets")

## The first evening, and one of its three cards is gone (New Game+ has closed the street): nobody lies there twice.
func _keep() -> void:
	await _city()
	c.book().merge({"shows": 0, "slot": 2, "won": 2, "taken": 2, "best": {"nc_oq_first": [1, 1], "nc_oq_suds": [1, 1]}}, true)
	c.book()["cards"] = [{"id": "nc_oq_ball", "role": 0, "hot": false, "twists": []}, {"id": "nc_cm_anchor", "role": 1, "hot": false, "twists": []}, {"id": "nc_nobody", "role": 2, "hot": false, "twists": []}]
	var ids: Array = b.cards().map(func(e): return e.id)
	check(ids.size() == 3 and ids.count("nc_oq_ball") == 1 and ids.count("nc_cm_anchor") == 1, "keep: three different ones (%s)" % str(ids))
