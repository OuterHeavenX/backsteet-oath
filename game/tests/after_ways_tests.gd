extends "res://tests/after_play_tests.gd"
## Everything the data promises for the evenings after the story is kept, and by its own way.

const MINE := ["reach", "stripe", "marks", "repaired", "letters_a", "letters_b", "hollis", "birdie", "twelfth", "tree", "own_a", "own_b", "own_c", "own_d", "records",
	"lost", "post", "late", "asleep", "wishes", "whole_line"]

func all_parts() -> Array:
	return MINE

func S() -> Node:
	return After.parts.story

# ---------------------------------------------------------------- what stood in the data and nobody could have
## The telephone of Seagate 1, the two on their bench, the department of a senior: each was written and could not be seen or heard.
func _repaired() -> void:
	await evening("sx_sea", "x:560", {"lamps": 40, "flags": ["sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_sea_open"]})
	for day in [false, true]:
		if day:
			GameState.set_flag("sx_day")
		await put(422.0, 234.0)                  # beside Arthur, who comes before every thing
		check(room().find_context(nico()).get("label", "") == "Telephone", "repaired: he can get at the telephone")
		await tap("interact", 3)
		check(await until(func(): return _toast("A line to upstairs"), 90), "repaired: and says something (%s)" % day)
		await frames(300)
	# every thing one can look at, in every place of the line and the tent, has something to say
	for f in DirAccess.get_files_at("res://data/after"):
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/after/" + f)) if f.ends_with(".json") else {}
		for r in d.get("rooms", {}):
			for p in d.rooms[r].get("props", []) + d.rooms[r].get("props+", []):
				var talk = p.get("talk", "")
				for id in (talk.map(func(x): return str(x[1])) if talk is Array else [str(talk)]):
					check(id == "" or Story.use_of(id).is_valid() or Content.looks.has(id) or Content.dialogue.has(id), "repaired: %s in %s has something to say" % [id, r])
	# Arthur and Birdie, the visit after the eleventh letter
	var book := {"list": 1, "plaque": 1, "opened": 1, "day": 7, "bench": 1, "arthur": 2, "off": 10, "drum": 7, "m25": 1, "m50": 1, "m75": 1, "home": 1, "phone": 1, "card": 1}
	await evening("oq_kettle", "x:900", {"lamps": 40, "flags": ["sx_day", "sx_sea_open", "boss_birdie"], "after": {"story": book}})
	await w.change_room("bw_steps", "x:900")
	await frames(200)
	check(npc("arthur") != null and npc("birdie") != null and not _says("sandwich"), "repaired: they sit there, and nobody is near")
	nico().position = Vector2(600, 262)
	check(await until(func(): return _says("Showing off"), 600), "repaired: he still cannot stand it")
	check(await until(func(): return _says("sandwich"), 900), "repaired: \"Eat your sandwich, Arthur.\"")
	await frames(240)
	tidy("the bench")
	# a senior with his department on his card
	await _under(0, [])
	var s: LineStop = await stop_at("senior", {"sec": 3})
	check(await until(func(): return w.hud.card_name == s.man.display_name.to_upper(), 900), "repaired: his card comes up")
	check(s.man.title != "" and w.hud.card_sub == s.man.title, "repaired: %s, %s" % [s.man.display_name, w.hud.card_sub])
	After.parts.line.give_up()
	await until(func(): return After.job == null, 600)

func _toast(part: String) -> bool:
	return w.hud.toast_box.get_children().any(func(c): return part in str(c.get_meta("said", [""])[0]))

func _says(text: String) -> bool:
	return room().bubbles.any(func(x): return is_instance_valid(x) and not x.is_queued_for_deletion() and x._label.text.replace("\n", " ").contains(text))

func _under(services: int, flags: Array, ever: Dictionary = {}, level: int = 22) -> void:
	await evening("sx_landing", "x:500", {"level": level, "lamps": 28, "after": {"line": {}, "line_ever": ever.merged({"services": services})}})
	for f in flags:
		GameState.set_flag(f)

# ---------------------------------------------------------------- the letters, from hand to hand
const READY := {"list": 1, "fresh": 1, "card": 1, "phone": 1, "arthur": 2, "price": 1, "asked": 1, "plaque": 1, "opened": 1, "day": 7, "off": 10, "drum": 7, "canal": 1, "m25": 1, "m50": 1,
	"m75": 1, "home": 1, "reply": 2}

## An evening with these letters in the bag (bits: 1 = the first); he comes in through the door, as after any other evening.
func _bag_of(found: int, given: int, to: String, at: String, more: Dictionary = {}) -> void:
	var b := READY.duplicate()
	b.merge({"found": found, "given": given})
	b.merge(more, true)
	await evening("oq_market", "x:500", {"lamps": 20, "after": {"story": b}, "flags": ["postgame_welcomed", "calls_told", "tess_roof_done", "sx_day", "sx_sea_open", "boss_birdie", "act4_welcomed"]})
	GameState.give_key("mailbag")
	GameState.quests["velvet3"] = {"state": "done", "step": 0}
	await w.change_room(to, at)
	await frames(140)
	await _hands_free(button)

## He presses his one button till he has his hands free again: boxes, letters and pictures go by.
func _hands_free(with: String, limit: int = 6000) -> bool:
	var n := 0
	var free := 0
	while n < limit and free < 40:
		var busy: bool = Story.busy or w.transitioning or w.dialogue.active or room() == null or room().cutscene or w.ui_layer.get_children().any(func(k): return k is LetterCard)
		free = 0 if busy else free + 1
		if busy and n % 30 == 0:
			await tap(with, 2)
			n += 2
		await frames(1)
		n += 1
	return free >= 40

## ACTION in front of him, and the letter is his; whatever is said afterwards comes to its end.
func _hand_over(no: int, who: String, to: String, at: String, by: String = "punch") -> void:
	button = by
	await _bag_of(1 << (no - 1), 0, to, at)
	var lamp := "ah_letter_%d" % no
	check(not After.lamps.burns(lamp) and npc(who) != null, "letter %d: %s is in %s" % [no, who, to])
	var taken := func(): return S().letter("given", no) or GameState.has_key("white_bottle")
	for i in 3:                                 # somebody may come round the corner just then
		await _street_free(who)
		check(await press_at(who), "letter %d: %s answers to a button" % [no, who])
		if await until(taken, 200):
			break
		await _hands_free(by)
	check(taken.call(), "letter %d: and takes it" % no)
	check(await _hands_free(by), "letter %d: with %s alone to the end" % [no, by])
	tidy("letter %d" % no)
	if no != 5:
		check(await until(func(): return After.lamps.burns(lamp), 200), "letter %d: a lamp comes on" % no)

## Nobody reads a letter with a gang behind him.
func _street_free(who: String) -> void:
	if npc(who) == null:
		return
	await put(npc(who).position.x - 30.0, npc(who).position.y + 14.0)
	await frames(60)
	check(await brawl(button, func(): return not room().combat_active(), 6000), "the street is free")
	await frames(60)

func _letters_a() -> void:
	await _hand_over(1, "dot", "int_diner", "x:300")
	await _hand_over(2, "otis", "ul_station", "x:300", "kick")
	await _hand_over(3, "benny", "int_rec", "x:300")
	await _hand_over(4, "lind", "up_velvet", "x:1000", "kick")

func _letters_b() -> void:
	await _hand_over(6, "sal", "cm_canalwalk", "x:360", "kick")
	await _hand_over(7, "hank", "int_canteen", "x:300")
	await _hand_over(8, "odette", "up_velvet", "x:860")
	await _hand_over(9, "strand_ed", "bw_midway", "x:460", "kick")
	await _hand_over(10, "gus", "int_bait", "x:260")

## The fifth goes over Rosa's counter and from there to Miss Hollis on the pier.
func _hollis() -> void:
	await _hand_over(5, "rosa", "int_pharmacy", "x:260")
	check(not After.lamps.burns("ah_letter_5") and GameState.has_key("white_bottle"), "hollis: the answer is still on its way")
	await close_and_load()                       # the game is closed with the bottle in his bag
	await w.change_room("cm_pier", "x:420")
	await frames(60)
	check(npc("hollis_sister") != null and await press_at("hollis_sister"), "hollis: she answers")
	check(await until(func(): return S().letter("given", 5), 300) and await _hands_free("kick"), "hollis: after forty-nine years")
	check(await until(func(): return After.lamps.burns("ah_letter_5"), 200) and not GameState.has_key("white_bottle"), "hollis: a lamp comes on")
	tidy("hollis")

## NOT YET: Birdie has to wait till Arthur has been asked.
func _birdie() -> void:
	button = "punch"
	await _bag_of(1 << 10, 0, "bw_carousel", "x:800")
	check(await press_at("birdie") and await _hands_free("punch") and not S().letter("given", 11), "birdie: not yet")
	await w.change_room("sx_sea", "x:620")
	await frames(60)
	check(await press_at("arthur") and await until(func(): return S().book().has("l11a"), 900) and await _hands_free("punch"), "birdie: Arthur says it is yet")
	await close_and_load()
	await w.change_room("bw_carousel", "x:800")
	await frames(90)
	check(await press_at("birdie") and await until(func(): return S().letter("given", 11), 600), "birdie: now it is hers")
	check(await _hands_free("punch"), "birdie: to the end")
	check(await until(func(): return After.lamps.burns("ah_letter_11"), 200), "birdie: a lamp comes on")
	tidy("birdie")
	await w.change_room("bw_steps", "x:900")
	await frames(60)
	check(npc("arthur") != null and npc("birdie") != null, "birdie: and there they sit")

## With eleven delivered there is one more at the bottom of the bag, and it is for his own door.
func _twelfth() -> void:
	button = "punch"
	await _bag_of(2047, 2046, "int_diner", "x:300")
	check(await press_at("dot") and await _hands_free("punch") and S().letter("found", 12), "twelfth: there is one more in the bag")
	await close_and_load()
	await w.change_room("oq_kettle", "x:900")
	await frames(90)
	check(await brawl("punch", func(): return not room().combat_active(), 6000), "twelfth: the street is free")
	await frames(60)
	check(await press_at("letter12"), "twelfth: he knocks at his own door")
	check(await _hands_free("punch", 9000), "twelfth: to the end")
	check(S().letter("given", 12) and await until(func(): return After.lamps.burns("ah_letter_12"), 200), "twelfth: a lamp in the window")
	tidy("twelfth")

# ---------------------------------------------------------------- the hat tree
func _tree() -> void:
	await evening("bw_midway", "x:500", {"lamps": 14, "after": {"story": READY.duplicate()}})
	var cost: Array = After.prizes.table().keys().filter(func(id): return After.prizes.prize(id).has("cost"))
	check(cost.size() == 26, "tree: 26 of the 44 can be bought (%d)" % cost.size())
	Pay.add_tickets(1200)
	After.lamps.give_key()                      # he has been given it at fifty, and it is worn out: only then there is another turn
	After.lamps._brass()["left"] = 0
	check(await press_at("prizes"), "tree: the walrus answers")
	check(await until(func(): return w.top_menu() is PrizeMenu, 900), "tree: and has something to sell")
	var m: PrizeMenu = w.top_menu()
	for t in ["hats", "records", "useful"]:
		var n := 0
		while m.tab != t and n < 5:
			_letter_key(KEY_E)
			await frames(8)
			n += 1
		for page in 6:
			for id in m.cells.map(func(c): return c.id):
				if not id in cost or GameState.has_prize(id):
					continue
				var had := Pay.have()
				var cell: Array = m.cells.filter(func(c): return c.id == id)
				cell[0].grab_focus()
				await frames(2)
				if m.chosen != id:
					await key("ui_accept")
				await key("ui_accept")
				await frames(3)
				var p: Dictionary = After.prizes.prize(id)
				check((GameState.has_prize(id) or p.has("again")) and Pay.have() == had - int(p.cost) and (id != "turn" or After.lamps.turns_left() == 1), "tree: %s is his, for %d" % [id, int(p.cost)])
				await frames(24)
			if m.ids().size() <= (page + 1) * PrizeMenu.PAGE:
				break
			m._page(1)
			await frames(8)
	check(cost.all(func(id): return GameState.has_prize(id) or id == "turn"), "tree: everything it sells, with two keys")
	await key("ui_cancel")
	await frames(20)
	check(w.top_menu() == null, "tree: and away")

func _letter_key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = down
		get_viewport().push_input(e)

# ---------------------------------------------------------------- two calls of every district, and its own one is among them
const OWN := {"old_quarter": ["nc_oq_sleep", "nc_oq_first"], "canal_market": ["nc_cm_clock", "nc_cm_fong"], "ironworks": ["nc_iy_key", "nc_iy_shift"], "neon_mile": ["nc_nm_stick", "nc_nm_daughter"],
	"underline": ["nc_ul_bulbs", "nc_ul_barber"], "floodgate": ["nc_fr_wall", "nc_fr_dog"], "boardwalk": ["nc_bw_ducks", "nc_bw_queue"], "uptown": ["nc_up_portrait", "nc_up_tailor"]}

func _own(places: Array) -> void:
	for place in places:
		await evening("oq_kettle", "x:900", {"level": 20, "lamps": 14, "flags": ["calls_told"]})
		for r in Content.rooms:
			if not r in BELOW:
				GameState.visited[r] = true
		c = After.parts.calls
		c.book().merge({"shows": 1, "slot": 0}, true)
		seed(1)
		for i in 2:
			var id: String = OWN[place][i]
			button = ["punch", "kick"][i]
			check(c.find(id).get("own", false) == (i == 0) and str(c.find(id).place) == place, "own: %s is a call of %s" % [id, place])
			c.take(id, 0, true)
			await until(func(): return c.state == "call" and c.kind != null, 3600)
			await frames(30)
			await _play(24000)
			check(await _to_the_sheet(), "own: %s has an end" % id)
			check(w.top_menu() is ResultSheet and w.top_menu().data.title != Act4Part.short("call dead"), "own: %s, won with %s alone" % [id, button])
			await press_sheet("stay")
			await until(func(): return After.job == null and not w.transitioning, 1800)
			await frames(60)
			check(After.lamps.burns("nc_%s_%d" % [place, 2 - i]), "own: %s, and lamp %d of %s comes on" % [id, 2 - i, place])
			tidy(id)

func _to_the_sheet() -> bool:
	var n := 0
	while n < 5400 and not w.top_menu() is ResultSheet:
		if not w.dialogue.active and nico() != null and n % 40 == 0:
			await tap(button, 2)
		await frames(4)
		n += 4
	return w.top_menu() is ResultSheet

func _own_a() -> void: await _own(["old_quarter", "canal_market"])
func _own_b() -> void: await _own(["ironworks", "neon_mile"])
func _own_c() -> void: await _own(["underline", "floodgate"])
func _own_d() -> void: await _own(["boardwalk", "uptown"])

# ---------------------------------------------------------------- Line 4
## The hand that lies behind the next doors, as long as it is not empty: [stop, ..]. What stands there has to be a stop that can come here.
var deals: Array = []
var _last_deal := ""

func _physics_process(_d: float) -> void:
	var l: Node = After.parts.get("line")
	if deals.is_empty() or l == null or not l.service or not l.book().has("hand") or not (l.book().hand as Array).is_empty() or l.step == "doors":
		return
	_last_deal = str(deals.pop_front())
	check(l.doors.can_come(_last_deal, l.book().get("kinds", [])) or false, "line: %s can stand behind a door of section %d" % [_last_deal, l.sec])
	l.book()["hand"] = [_last_deal]

const ALL_OPEN := ["sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open", "sx_kettle_seen", "sx_kettle_open", "sx_sea_seen", "sx_sea_open"]

## Down the lift, to the board, and off. `wish`: what Arthur has on his mind tonight.
func _service(from: String, wish: String = "") -> Node:
	var l: Node = After.parts.line
	l.begin(from, 0)
	await until(func(): return l.service and not l.book().is_empty(), 60)
	if wish != "":
		check(l.wishes.rows().keys().filter(func(k): return GameState.check(l.wishes.NEEDS.get(k, ""))).has(wish), "wish: %s is one he can have today" % wish)
		l.wishes.restore(wish, false)
		l.book()["wish"] = wish
	return l

## Twelve of the twenty records, chosen with the cards on the table; the twelfth one is a lamp.
func _records() -> void:
	var twelve: Array = After.parts.line.own().records.keys()
	await _under(3, ALL_OPEN + ["sx_day"])
	GameState.quests["harold3"] = {"state": "done", "step": 0}       # the twentieth lies there only when Walter has his piano, and seldom
	var l: Node = After.parts.line
	var heard: Array = []
	for i in 200:
		var had: Array = l.book("line_ever").get("heard", []).duplicate()
		if had.size() >= twelve.size():
			break
		check(After.lamps.burns("sx_records") == (had.size() >= 12) or had.size() == 12, "records: %d of them, and the lamp" % had.size())
		var id := [""]
		(func(): id[0] = await l.records.choose("start")).call()
		if not await until(func(): return w.top_menu() is CardBoard, 300):
			break
		var m: CardBoard = w.top_menu()
		await frames(10)
		var new: Array = m.cards.filter(func(k): return not str(k.info.id) in had)
		m._born = 0
		(new[0] if not new.is_empty() else m.cards[0]).pressed.emit()
		await until(func(): return id[0] != "", 600)
		heard.append(id[0])
		if l.book("line_ever").heard.size() == 12:
			check(await until(func(): return After.lamps.burns("sx_records"), 200), "records: the twelfth lights a lamp")
		l.records.end_service()
		await frames(20)
	check(l.book("line_ever").heard.size() == 20, "records: all twenty lie on the table sooner or later (%d, %s)" % [l.book("line_ever").heard.size(), twelve.filter(func(k): return not k in l.book("line_ever").heard)])
	tidy("records")

func _lost_with(there: Array, lamp: String) -> void:
	await _under(6, ALL_OPEN, {"lost": there})
	deals = ["lost"]
	var l := await _service("landing", "found")
	check(not After.lamps.burns(lamp), "%s: %d are up" % [lamp, there.size()])
	check(await ride_on("punch", func(): return l.book("line_ever").get("lost", []).size() > there.size(), 30000), "%s: one more comes up with him" % lamp)
	check(l.wishes.done, "wish found: come true")
	deals = []
	l.give_up()
	await until(func(): return After.job == null, 900)
	check(await until(func(): return After.lamps.burns(lamp), 600), "%s: a lamp comes on" % lamp)

func _lost() -> void:
	var all: Array = After.parts.line.own().lost.map(func(x): return x.id)
	await _lost_with(all.slice(0, 4), "sx_lost5")
	await _lost_with(all.slice(0, 9), "sx_lost10")

## One wish after the other, each in a service of its own, by the stop that it asks for.
func _at_it(l: Node, stops: Array) -> bool:
	if stops.is_empty():
		return l.stop is LinePlatform and room().room_id == "sx_sea" and l.stop.get("flaps") != null
	return l.stop is LineStop and l.stop.id == stops[0] and l.step != "doors"

## The sack on his shoulder and west with it, whoever stands there.
func _carry() -> void:
	var l: Node = After.parts.line
	while _at_it(l, ["mail"]) and nico() != null:
		var to: float = nico().position.x - 60.0 if l.stop.where == "nico" else (l.stop.sack.position.x if is_instance_valid(l.stop.sack) else nico().position.x)
		var d := Vector2(to, (l.stop.sack.position.y if is_instance_valid(l.stop.sack) and l.stop.where != "nico" else 281.0)) - nico().position
		steer(Vector2(0.0 if absf(d.x) < 6.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
		await frames(2)
	steer(Vector2.ZERO)

## He stands beside Arthur and asks him one question after the other; in between he keeps the men from their work.
func _delay() -> void:
	var l: Node = After.parts.line
	while _at_it(l, []) and nico() != null and not l.stop.over:
		var s = l.stop
		var him: NPC = s.arthur.him
		if s.arthur.can_ask() and is_instance_valid(him):
			var d := him.position + Vector2(24.0 if nico().position.x > him.position.x else -24.0, 0) - nico().position
			steer(Vector2(0.0 if absf(d.x) < 9.0 else signf(d.x), 0.0 if absf(d.y) < 7.0 else signf(d.y)))
			if absf(d.x) < 9.0 and absf(d.y) < 7.0:
				await tap("interact", 2)
			await frames(2)
		else:
			await brawl("punch", func(): return not _at_it(l, []) or s.over or s.arthur.can_ask(), 60)
			await frames(2)
	steer(Vector2.ZERO)

func _wish(id: String, stops: Array, opts: Dictionary = {}) -> void:
	var flags: Array = ALL_OPEN + opts.get("flags", [])
	await _under(9, flags, opts.get("ever", {}), opts.get("level", 22))
	S().book()["canal"] = 1
	deals = stops.duplicate()
	var l := await _service(opts.get("from", "landing"), id)
	var over := func(): return l.wishes.done or After.job == null
	var plays: Callable = opts.get("plays", func(): await brawl(opts.get("button", "punch"), func(): return over.call() or not _at_it(l, stops), 9000))
	for i in maxi(stops.size(), 1):             # in the stop he asks for he knows what it is about
		await ride_on(opts.get("button", "punch"), func(): return over.call() or _at_it(l, stops), 9000, func(): return "ride")
		if _at_it(l, stops):
			await plays.call()
	check(await ride_on(opts.get("button", "punch"), over, 40000, func(): return "ride"), "wish %s: come true (%s, %s)" % [id, _last_deal, l.book()])
	deals = []
	l.give_up()
	await until(func(): return After.job == null, 900)

func _post() -> void:
	await _wish("post", ["mail", "mail"], {"from": "sx_salt", "plays": _carry})

func _late() -> void:
	await _wish("late", [], {"flags": ["sx_day"], "from": "sx_kettle", "plays": _delay})

## The third time that five sleep on is a lamp as well.
func _asleep() -> void:
	await _wish("asleep", ["hush", "hush", "hush"], {"button": "kick", "ever": {"asleep": 2}})
	check(await until(func(): return After.lamps.burns("sx_asleep"), 600), "sx_asleep: the third time a lamp comes on")

func _wishes() -> void:
	await _wish("early", ["express", "express"], {"from": "sx_kettle"})
	await _wish("unseen", ["dark", "dark"], {"flags": ["sx_day"]})
	await _wish("hat", ["box", "box", "box"])
	await _wish("thirsty", [])
	await _wish("clean", [], {"from": "sx_canal"})

## From the landing to the sea and on, with everything still in the bag.
func _whole_line() -> void:
	await _under(9, ALL_OPEN + ["sx_day"])
	var l := await _service("landing", "through")
	check(not After.lamps.burns("sx_through") and not After.lamps.burns("sx_depth6"), "whole_line: two dark lamps")
	check(await ride_on("punch", func(): return After.lamps.burns("sx_through") or After.job == null, 60000, func(): return "ride"), "whole_line: to the sea, and nothing sent up")
	check(l.wishes.done, "wish through: come true")
	check(await ride_on("punch", func(): return After.lamps.burns("sx_depth6") or After.job == null, 60000, func(): return "ride") and After.lamps.burns("sx_depth6"), "whole_line: deeper than the last station")
	l.give_up()
	await until(func(): return After.job == null, 900)

# ---------------------------------------------------------------- the last level, and the four times the whole town looks up
func _stripe() -> void:
	await evening("oq_kettle", "x:900", {"level": GameState.MAX_LEVEL, "lamps": 14, "flags": ["calls_told"]})
	GameState.xp = GameState.xp_needed(GameState.MAX_LEVEL) - 1
	c = After.parts.calls
	button = "punch"
	var had: int = Pay.have()
	c.take("nc_oq_first", 0, true)
	await until(func(): return c.state == "call" and c.kind != null, 3600)
	await _play(24000)
	check(await _to_the_sheet(), "stripe: a call at the last level")
	await press_sheet("stay")
	await until(func(): return After.job == null and not w.transitioning, 1800)
	check(GameState.stripes() == 1 and GameState.level == GameState.MAX_LEVEL and Pay.have() >= had + 10, "stripe: the bar runs over: one night stripe, ten tickets")
	tidy("stripe")

## One lamp short of it he hands over a letter; what the town has to say about it begins where he walks in.
func _marks() -> void:
	button = "punch"
	for row in [[25, "oq_roof", "m25"], [50, "int_diner", "m50"], [75, "int_diner", "m75"], [100, "oq_roof", "roof"]]:
		var n: int = row[0]
		var last := "ah_letter_%d" % (3 if n < 100 else 12)
		var book := READY.duplicate()
		book.merge({"found": 4 if n < 100 else 4095, "given": 0 if n < 100 else 2047, "drum": 8, "off": 10}, true)
		for k in ["m25", "m50", "m75"]:
			if n <= int(k.substr(1)):
				book.erase(k)
		var lit: Array = Content.after.lamps.lamps.map(func(l): return l.id).filter(func(id): return id != last).slice(0, n - 1)
		await evening("oq_market", "x:500", {"lit": lit, "after": {"story": book}, "flags": ["postgame_welcomed", "calls_told", "tess_roof_done", "sx_day", "act4_welcomed"]})
		GameState.give_key("mailbag")
		GameState.after.get("prizes", {}).erase("pass")
		check(After.lamps.count() == n - 1, "marks: %d burn" % After.lamps.count())
		await w.change_room("int_rec" if n < 100 else "oq_kettle", "x:300" if n < 100 else "x:900")
		await frames(90)
		await _hands_free("punch")
		check(await brawl("punch", func(): return not room().combat_active(), 6000), "marks: the street is free")
		check(await press_at("benny" if n < 100 else "letter12"), "marks: the letter for the %dth" % n)
		await _hands_free("punch", 9000)
		check(await until(func(): return After.lamps.count() >= n, 300), "marks: %d (%d)" % [n, After.lamps.count()])
		await _put_all_away()
		if n == 25:
			check(GameState.has_prize("pass") and w.bus_fare() == 0, "marks: the night bus costs nothing any more")
		await close_and_load()                   # he closes the game before he has been told
		await w.change_room(row[1], "x:300")
		check(await until(func(): return S().book().has(row[2]) or n == 100 and Story.busy, 1500), "marks: %s begins where he walks in" % row[2])
		if n == 100:                             # the end of it all: his name, in his own hand
			check(await until(func(): return w.ui_layer.get_children().any(func(k): return k is SignField), 9000), "marks: he may sign the list")
			for k in w.ui_layer.get_children():
				if k is SignField:
					k.by_himself()
			check(await until(func(): return S().book().has("roof"), 3000), "marks: a hundred lamps, and the roof")
		else:
			await _hands_free("punch", 14000)
			await _put_all_away()
			check(not Story.busy, "marks: %s comes to its end" % row[2])
		if n == 50:
			check(After.lamps.turns_left() == 12, "marks: the brass key, a dozen turns, though he has closed the game before he had it (%d)" % After.lamps.turns_left())
			Pay.add_tickets(40)
			check(After.prizes.buy("turn"), "marks: and one more from the hat tree")
			w.autosave()
			await close_and_load()
			check(After.lamps.turns_left() == 13, "marks: all thirteen lie in the save (%d)" % After.lamps.turns_left())

func _put_all_away() -> void:
	for i in 20:
		await frames(30)
		var m: Control = w.top_menu()
		if m is LampMenu:
			m.hurry()
			m.close()
		elif m != null:
			_put_away(m)
		elif not Story.busy and i > 8:
			return

# ---------------------------------------------------------------- whatever has something to say can be got at
## (At odd services an inspector sits over the lunchbox on the landing, and he comes first.)
## A tour through the whole city with a finished game: whoever and whatever the new part listens to stands so that a button gets there.
func _reach() -> void:
	for turn in 2:
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/saves_1_8_0/save_finished_all.json"))
		await evening("oq_market", "x:500", {"lamps": 60, "after": {"story": READY.merged({"found": 2047 if turn == 0 else 0, "given": 0, "l11a": 1, "bench": turn, "phone": 2}, true), "line_ever": {"services": 10 + 2 * turn, "lost": ["runner", "groom"]}}})
		GameState.quests = d.data.story.quests
		for f in d.data.story.flags:
			GameState.set_flag(str(f))
		for f in ALL_OPEN + ["sx_day", "sx_lift", "sx_hatch", "bt_open", "bt_met", "calls_told", "lamp_list", "act4_welcomed", "postgame_welcomed", "tess_roof_done", "boss_birdie"]:
			GameState.set_flag(f)
		var never: Array = []
		var n := 0
		for id in Content.rooms:
			if str(Content.rooms[id].get("kind", "")) == "train" or id in ["ul_train", "sx_bore"]:
				continue
			await w.change_room(id, "x:300")
			await frames(50)
			await _hands_free("punch", 9000)
			await _put_all_away()
			if room() == null or room().room_id != id:
				continue
			var all: Array = room().npcs.filter(func(x): return After.wants("talk_" + x.npc_id) or After.parts.opening._mail_for(room(), x)) \
				+ room().props.filter(func(p): return p.can_use() and p.type != "bus_stop")
			for x in all:
				if not is_instance_valid(x):
					continue
				n += 1
				var got := false
				var why := ""
				for dx in range(-48, 49, 3):
					for dy in ([2, 10, 18] if not got else []):
						nico().position = room().clamp_ground(x.position + Vector2(dx, dy))
						var k: Dictionary = room().find_context(nico())
						if k.get("node") == x:
							got = true
							break
						why = str(k.get("label", "")) if k.has("label") else why
				if not got and (x is Prop or x.talkable):        # (who only walks up and down has nothing to say and does not ask to be spoken to)
					never.append("%s: %s (%s%s)" % [id, x.npc_id if x is NPC else x.talk, "not talkable " if x is NPC and not x.talkable else "", why])
		check(n > 80 and never.is_empty(), "reach: %d things and people, out of reach: %s" % [n, "; ".join(never)])
