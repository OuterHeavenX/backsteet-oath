extends "res://tests/after_base.gd"
## A service of Line 4 from the board to the sheet (scripts/after/line.gd, line_doors.gd, line_bag.gd, ui/line_board.gd, ui/line_cards.gd).
## The bot has one thumb and one button: it walks to a door and strikes there, fights, walks west when nobody is left, and takes at the
## tube what the test tells it to.

const PARTS := ["floor", "deal", "platforms", "bag", "first", "first_kick", "sizes", "choose", "saved", "saved_station", "ko", "ko_caught", "ko_guard", "leave", "leave_once", "leave_low", "drill_ko", "mailcar", "station_stop", "loop",
	"day", "idle", "ten18", "ten30", "pays", "pays_kick", "pays_hot", "pays_hot_kick", "board", "ways", "wake", "looks"]

var l: Node:
	get: return After.parts.line
var last_home := {}

func _landing(opts: Dictionary = {}, ever := {}, flags: Array = []) -> void:
	var o := {"level": 18, "lamps": 28}
	o.merge(opts, true)
	o["after"] = {"line_ever": ever, "line": {}}
	await evening("sx_landing", "x:500", o)
	for f in flags:
		GameState.set_flag(f)
	last_home = {}
	rode_by = []
	if not l.home.is_connected(_at_home):
		l.home.connect(_at_home)
		l.stopped.connect(_stop_over)

func _at_home(res: Dictionary) -> void:
	last_home = res

var clock: Array = []                # how long each stop took, in seconds
var _since := 0

func _stop_over(worth: Dictionary) -> void:
	clock.append("%s %d s" % [l.stop.id if l.stop is LineStop else l.stop.kind + " " + room().room_id if l.stop != null else "?", (Engine.get_physics_frames() - _since) / 60])
	_since = Engine.get_physics_frames()

const OPEN := ["sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open", "sx_kettle_seen", "sx_kettle_open", "sx_sea_seen", "sx_sea_open"]
const FOUND := ["runner", "tuesday", "tour", "groom", "plumber", "mime", "census", "courier2", "teacher", "trainee"]

func _begin(from: String = "landing", hot: int = 0) -> void:
	l.begin(from, hot)
	check(await ride_on("punch", at_doors if l.book().get("step", "doors") == "doors" else func(): return l.stop is LinePlatform, 3000), "begin: a service from %s" % from)

# ---------------------------------------------------------------- what is dealt
## Money he had no time to pick up is his when the next stop begins.
func _floor() -> void:
	await evening("ul_station", "x:900", {"level": 18})
	var before: int = GameState.cash
	room().spawn_cash(40, nico().position + Vector2(300, 0))
	After.parts.line._pocket()                 # what the curtain does first, wherever it leads
	After.parts.line._sweep()
	check(GameState.cash == before + 40 and room().pickups.is_empty(), "floor: it is his, and nothing lies about (%d)" % (GameState.cash - before))
	await frames(60)
	tidy("floor")

func _deal() -> void:
	await _landing({"level": 24}, {"services": 12, "lost": ["runner"]}, OPEN)
	GameState.after["story"] = {"canal": 1, "found": 1}
	l.service = true
	var hands := 0
	var bad: Array = []
	var rares := {}
	for n in 60:
		var day := n % 2 == 1
		GameState.set_flag("sx_day", day)
		GameState.after["line"] = {"on": true, "from": "landing", "seed": 1000 + n * 77, "stop": 0}
		GameState.after.line_ever["services"] = [0, 1, 3, 5, 6, 12][n % 6] if n < 30 else 12
		GameState.after.line_ever["seen"] = [] if n % 3 == 0 else l.doors.rows().keys()
		GameState.after.line_ever["lost"] = FOUND if n % 5 == 4 else ["runner"]
		var service_lost := 0
		for s in range(1, 6):
			l._new_section(s)
			var phones := 0
			var mails := 0
			for i in LineDoors.stops(s):
				l.book()["stop"] = i
				GameState.hp = GameState.max_hp() if i < 2 else 40
				var hand: Array = l.doors.deal()
				hands += 1
				phones += hand.count("phone")
				mails += hand.count("mail")
				service_lost += hand.count("lost")
				var tag := "n%d s%d.%d %s" % [n, s, i, hand]
				var first: bool = int(l.doors.services()) == 0 and s == 1
				if hand.size() != 3 and not first:
					bad.append("size " + tag)
				if hand.any(func(h): return h in l.book().took or hand.count(h) > 1):
					bad.append("twice " + tag)
				var c: Array = hand.map(func(h): return int(l.doors.rows()[h].coins))
				if hand.size() == 3 and c[0] == c[1] and c[1] == c[2] and not first:
					bad.append("coins " + tag)
				if hand.filter(func(h): return l.doors.rows()[h].kind == "rest").size() == 3:
					bad.append("only rest " + tag)
				if hand.any(func(h): return not l.doors.can_come(h, l.book().kinds) and not first):
					bad.append("cannot " + tag)
				if day and l.dodging() and "drill" in hand or day and not l.dodging() and "check" in hand and not first:
					bad.append("turns " + tag)
				for h in hand:
					if l.doors.rows()[h].get("rare", false):
						rares[h] = true
				var before := hand.duplicate()
				l.book()["took"] = l.book().took + [hand[(n + i) % hand.size()]]
				if i == 0:
					check(before == l.book().hand, "deal: the hand lies in the book")
			if phones != 1:
				bad.append("%d phones n%d s%d" % [phones, n, s])
			if mails > 1 or (s >= 2 and mails != 1 and n < 30 and l.doors.known() >= 2 and not "mail" in l.book().took and mails == 0):
				bad.append("%d mails n%d s%d" % [mails, n, s])
		if service_lost != 1 and n % 5 != 4:
			bad.append("%d lost n%d" % [service_lost, n])
	check(hands > 900, "deal: %d hands" % hands)
	check(bad.is_empty(), "deal: %d broken hands: %s" % [bad.size(), "; ".join(bad.slice(0, 5))])
	check(rares.size() == 4, "deal: all four rare doors have come (%s)" % [rares.keys()])
	# a rare door comes for certain in the first service after its threshold
	for id in ["choir", "whale", "cake", "moles"]:
		var after := int(l.doors.rows()[id].after)
		for n in 12:
			GameState.after["line"] = {"on": true, "from": "landing", "seed": 31 + n * 13, "stop": 0}
			GameState.after.line_ever["services"] = after
			GameState.after.line_ever["seen"] = l.doors.rows().keys().filter(func(k): return k != id)
			l._new_section(1)
			var there := false
			for i in 3:
				l.book()["stop"] = i
				there = there or id in l.doors.deal()
			check(there, "deal: %s in the first section after %d services (seed %d)" % [id, after, 31 + n * 13])
	# the same seed deals the same hand, whatever else has happened
	GameState.after["line"] = {"on": true, "from": "landing", "seed": 4711, "stop": 1}
	l._new_section(2)
	var one: Array = l.doors.deal().duplicate()
	GameState.after["line"] = {"on": true, "from": "landing", "seed": 4711, "stop": 1}
	l._new_section(2)
	check(one == l.doors.deal(), "deal: a seed is a seed")
	for g in l.own().dodgers.dodge_says:
		for k in ["brawler", "flanker", "weapon"]:
			check(Content._enemy_id_valid("%s_%s" % [g, k]), "deal: %s_%s exists" % [g, k])
	l.service = false
	GameState.after["line"] = {}

func _platforms() -> void:
	await _landing({}, {"services": 5}, OPEN)
	l.service = true
	var got := {}
	var bad: Array = []
	var last := {}
	for n in 80:
		GameState.after["line"] = {"seed": n * 31 + 5, "last": last}
		var had: Array = []
		for s in range(1, 9):
			l.sec = s
			l.book()["sec"] = s
			var before := str(l.book().get("last", {}).get(LineDoors.station(s), ""))
			var k: String = l.doors.platform_kind()
			if k == before and not ("guard" in had and "quiet" in had) or k in had and k != "rush":
				bad.append("n%d s%d %s after %s" % [n, s, k, before])
			had.append(k)
			got[k] = int(got.get(k, 0)) + 1
		last = l.book().last
	check(bad.is_empty(), "platforms: never the same twice running, one guard, one quiet (%s)" % ["; ".join(bad.slice(0, 4))])
	check(got.size() == 3, "platforms: rush, guard and quiet (%s)" % [got])
	GameState.set_flag("sx_day")
	got = {}
	for n in 60:
		GameState.after["line"] = {"seed": n * 31 + 5}
		l.sec = 1 + n % 4
		got["%d %s" % [l.sec % 2, l.doors.platform_kind()]] = true
	check(got.has("1 dodgers") and got.has("0 drill") and not got.has("1 drill") and not got.has("0 rush"), "platforms: after Opening Day they take turns (%s)" % [got.keys()])
	l.service = false
	GameState.after["line"] = {}

func _bag() -> void:
	await _landing()
	var b: LineBag = l.bag
	l.heat = 0
	b.add(8.0, 4)
	var d := b.whole()
	check(d.cash == 112 and absi(d.xp - roundi(GameState.xp_needed(18) * 0.16)) <= 1 and d.tickets == 4, "bag: eight coins at level 18 are $112 and 16 percent (%s)" % [d])
	var half := b.take(0.5)
	check(half.cash == 56 and half.tickets == 2 and b.empty(), "bag: half of it, and it is empty")
	var sum := 0.0
	for i in 4:
		l.book()["through"] = i
		b.add(8.0)
		sum += 112.0 * (1.0 + 0.2 * i)
	check(b.whole().cash == roundi(sum) and LineBag.times(b.through()) == "x1.6", "bag: the whole line in one breath: $%d" % roundi(sum))
	l.book()["through"] = 9
	check(b.through() == 1.6, "bag: x1.6 at most")
	l.book()["through"] = 0
	l.book()["bag"] = null
	l.heat = 5
	b.add(1.0)
	check(b.whole().cash == roundi(14.0 * 2.25), "bag: heat 5 pays 125 percent more")
	l.heat = 0
	l.book()["bag"] = null
	# extra coins never add up
	l.book()["road"] = true
	l.records.on = ["landlords"]
	check(l.doors.coins("check") == 3 and l.doors.coins("tea") == 0, "bag: CLEAR ROAD and the landlords together are one coin")
	l.book()["road"] = false
	check(l.doors.coins("check") == 3, "bag: the landlords alone as well")
	l.records.end_service()
	check(l.doors.coins("check") == 2, "bag: and without them two")
	for x in [[1.0, "x1"], [1.2, "x1.2"], [1.25, "x1.25"], [2.0, "x2"], [10.0, "x10"]]:
		check(LineBag.times(x[0]) == x[1], "bag: %s" % x[1])

# ---------------------------------------------------------------- a service
## The very first one: one door, then three, then what is left; Mr. Boggs; the first tube; home.
func _first() -> void:
	await _first_ride("punch")

func _first_kick() -> void:
	await _first_ride("kick")

func _first_ride(button: String) -> void:
	await _landing({"level": 16})
	await _begin()
	check(l.book().hand == ["check"], "first: one door, and it says TICKET CHECK")
	await snap("first_door")
	var xp0 := Pay.grown(After.began)
	var tickets0 := Pay.have()
	check(await ride_on(button, func(): return l.step == "stop" and l._black == null, 1500), "first: he goes in")
	await frames(20)
	await snap("rule")
	check(await ride_on(button, func(): return at_doors() and int(l.book().stop) == 1, 9000), "first: the second hand")
	Settings.show_hints = true
	w.hud.show_hint(Act4Part.short("sx_hint_bag"), 1.5)
	await frames(8)
	check("sx_hint_bag" in l.doors.ever("hints"), "first: he is told what happens to the bag before he can lose it")
	check(l.signs.cards.all(func(c): return not w.hud.hint_panel.get_global_rect().intersects(Rect2(c.at - LineDoors.SIZE * 0.5, LineDoors.SIZE))), "first: and it does not hang over the signs (%s)" % w.hud.hint_panel.get_global_rect())
	Settings.show_hints = false
	check(l.book().hand == ["phone", "gate", "lost"], "first: TELEPHONE, THE BARRIER, SOMEBODY LOST")
	check(l.bag.whole().cash == roundi(2 * 13.0) and l.bag.whole().tickets == 1, "first: two coins in the bag (%s)" % [l.bag.whole()])
	await frames(60)
	await snap("three_doors")
	check(await ride_on(button, func(): return at_doors() and int(l.book().stop) == 2, 9000), "first: the third hand")
	check(l.book().hand.slice(0, 2) == ["tea", "trunks"], "first: TEA and LEFT LUGGAGE (%s)" % [l.book().hand])
	check(await ride_on(button, func(): return l.stop is LinePlatform, 9000), "first: Salt Street")
	check(l.stop.kind == "guardian" and room().room_id == "sx_salt", "first: Mr. Boggs waits")
	var before: Dictionary = l.bag.whole()
	check(await ride_on(button, func(): return w.top_menu() is LineCards, 16000), "first: he is through, and stands at the tube")
	check(l.bag.empty() and GameState.has_flag("sx_salt_open") and before.xp > 0, "first: the first one is on the house, the bag has gone up")
	check((w.top_menu() as LineCards).cards.size() == 2, "first: an empty bag needs no sending")
	await frames(20)
	await snap("cards_first")
	check(await ride_on(button, func(): return w.top_menu() is ResultSheet, 3000, func(): return "home"), "first: GO HOME")
	check(int(l.ever().services) == 1 and l.ever().depth == 1 and not l.book().on, "first: one service, depth 1, and it is written down")
	var said: Dictionary = (w.top_menu() as ResultSheet).data
	check(said.xp[0] >= before.xp and said.cash >= before.cash and said.tickets >= before.tickets, "first: the sheet names what the tube has paid (%s XP, $%s, %s; the bag had %s)" % [said.xp[0], said.cash, said.tickets, before])
	var for_lamps: int = said.lamps.size() * int(After.lamps.own().get("tickets", 3))
	check(Pay.have() - tickets0 == said.tickets + for_lamps, "first: and it was paid once (%d in the purse, %d on the sheet, %d for lamps)" % [Pay.have() - tickets0, said.tickets, for_lamps])
	check(not Act4Part.short("sx_wake") in str(said.get("rows", [])), "first: nothing was in his pockets (%s)" % [said.get("rows", [])])
	await press_sheet("stay")
	check(await until(func(): return not last_home.is_empty(), 900) and room().room_id == "sx_landing", "first: in the landing")
	check(Pay.grown(After.began) >= xp0, "first: with what he has earned")
	await quiet_moment()
	tidy("first")

## On a phone the picture is lower and wider, on an old iPad narrower: the three signs, the cards and the board have to fit all the same.
func _sizes() -> void:
	for size in [Vector2i(1280, 960), Vector2i(2338, 1080), Vector2i(1280, 720)]:
		get_window().size = size
		await _landing({}, {"services": 3, "seen": ["check"]}, OPEN + ["sx_day"])
		InputPrompts.kind = "touch"
		await _begin()
		var out := room().get_viewport().get_visible_rect()
		print("NOTE sizes: %s is %s units" % [size, out.size])
		for c in l.signs.cards:
			var r := Rect2(c.at - LineDoors.SIZE * 0.5, LineDoors.SIZE)
			check(out.encloses(r), "sizes: the whole sign is on the screen (%s in %s)" % [r, out.size])
			check(not r.intersects(Rect2(0, 0, 196, 57)), "sizes: and not behind his health (%s)" % r)
			check(r.position.x > 4.0 + LineBag.Hud.WIDEST, "sizes: and beside the bag (%s)" % r)
		l.bag.data().merge({"xp": 12876, "cash": 3450, "tickets": 36}, true)
		await frames(240)
		check(l.show_._wide(6.5) <= LineBag.Hud.WIDEST, "sizes: the fullest bag leaves them room (%d)" % l.show_._wide(6.5))
		await snap("signs_%d" % size.x)
		l._no_signs()
		await frames(4)
		l.bag.add(6.0, 3)
		l._step("cards")
		l._ride(l.run)
		await ride_on("punch", func(): return w.top_menu() is LineCards, 2000)
		await frames(20)
		await screen(w.top_menu(), "the cards at %s" % size)
		w.top_menu()._born = -9999
		w.top_menu()._choose("home")
		await until(func(): return w.top_menu() is ResultSheet, 900)
		await press_sheet("go")
		await until(func(): return w.top_menu() is LineBoard, 900)
		await frames(20)
		await screen(w.top_menu(), "the board at %s" % size)
		w.top_menu()._choose(false)
		await quiet_moment()
		tidy("sizes")

## A tap, walking in, and ACTION; whoever walks past stays before the doors.
func _choose() -> void:
	await _landing({}, {"services": 3, "seen": ["check"]}, OPEN)
	await _begin()
	check(l.signs.cards.size() == 3 and room().offers.size() == 3, "choose: three doors")
	var out := room().get_viewport().get_visible_rect()
	for c in l.signs.cards:
		var r := Rect2(c.at - LineDoors.SIZE * 0.5, LineDoors.SIZE)
		check(out.encloses(r), "choose: the whole sign is on the screen (%s in %s)" % [r, out.size])
	steer(Vector2.LEFT)
	await frames(240)
	steer(Vector2.ZERO)
	check(at_doors() and nico().position.x > 1390.0, "choose: walking past leads nowhere")
	var c2: Dictionary = l.signs.cards[1]
	var e := InputEventScreenTouch.new()
	e.position = c2.at + Vector2(30, 10)
	e.pressed = true
	get_viewport().push_input(e, true)
	await frames(3)
	check(l.signs.taken == c2.row.id, "choose: a tap on the sign takes it")
	check(await until(func(): return l.stop != null and l._black == null and l.stop.id == ("check" if l.stop.get_script().resource_path.ends_with("stop_check.gd") and c2.row.id == "check" else c2.row.id), 900), "choose: and it is that stop")
	check(l.signs == null, "choose: the signs are gone")
	check(await ride_on("punch", at_doors, 9000), "choose: on to the next hand")
	var c0: Dictionary = l.signs.cards[0]
	nico().position = Vector2(c0.x, 262)
	steer(Vector2.UP)
	check(await until(func(): return l.signs == null or l.signs.taken == c0.row.id, 200), "choose: walking in takes it")
	steer(Vector2.ZERO)
	check(await ride_on("punch", at_doors, 9000), "choose: the third hand")
	c0 = l.signs.cards[0]
	nico().position = Vector2(c0.x + 10, 281)
	await frames(4)
	check(nico().context_short() == "GO IN", "choose: the button says GO IN (%s)" % nico().context_short())
	await tap("interact")
	check(l.signs != null and l.signs.taken == c0.row.id, "choose: ACTION takes it (%s)" % ["" if l.signs == null else l.signs.taken])
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("choose")

# ---------------------------------------------------------------- closed and loaded
func _reload(what: String) -> Dictionary:
	var before: Dictionary = GameState.after.line.duplicate(true)
	var bag: Dictionary = l.bag.whole()
	var hp := nico().hp
	await close_and_load()
	check(After.job == l and l.service, what + ": the service goes on")
	check(npc("biscuit") == null, what + ": without the dog")
	check(l.bag.whole() == bag, what + ": the same bag (%s, %s)" % [bag, l.bag.whole()])
	return {"book": before, "hp": hp}

func _saved() -> void:
	await _landing({"level": 20}, {"services": 4, "seen": ["check", "gate"]}, OPEN + ["follower_biscuit"])
	await _begin("landing")
	god = false
	check(await until(at_doors), "saved: at the doors")
	god = true
	check(await ride_on("punch", func(): return at_doors() and int(l.book().stop) == 1, 9000), "saved: the second hand")
	god = false
	nico().hp = 61
	l._save()
	var had := await _reload("saved, doors")
	check(await until(at_doors, 900), "saved: the doors rise again")
	check(l.book().hand == had.book.hand and l.records.on == had.book.rec.on, "saved: the same three signs, the same record (%s)" % [l.book().hand])
	check(absi(nico().hp - 61) <= 2, "saved: the same health (%d)" % nico().hp)
	check(l._kinds == had.book.kinds, "saved: the same people")
	god = true
	# closed in the middle of a stop: the hand before it
	var hand: Array = l.book().hand.duplicate()
	var bag: Dictionary = l.bag.whole()
	check(await ride_on("punch", func(): return l.step == "stop" and l._black == null, 1500), "saved: in a stop")
	await frames(60)
	await close_and_load()
	check(await until(at_doors, 900) and l.book().hand == hand and l.bag.whole() == bag, "saved: closed in a stop, back at the same doors")
	check(int(l.book().stop) == 1 and l.book().took.size() == 1, "saved: nothing counted twice")
	check(await ride_on("punch", func(): return at_doors() and int(l.book().stop) == 2, 9000), "saved: and on to the third")
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("saved")
	await close_and_load()
	check(After.job == null and room().room_id == "sx_landing", "saved: when it is over nothing goes on")

func _saved_station() -> void:
	await _landing({"level": 20}, {"services": 4, "seen": ["check"]}, ["sx_salt_seen", "sx_salt_open", "sx_canal_seen"])
	await _begin("sx_canal")
	check(l.stop.kind == "guardian" and room().room_id == "sx_canal" and l.sec == 2, "station: amber begins with Miss Reed")
	await _reload("station, platform")
	check(await until(func(): return l.stop is LinePlatform and l.stop.kind == "guardian", 900), "station: she is there again")
	check(await ride_on("punch", func(): return w.top_menu() is LineCards, 16000), "station: at the tube")
	check(l.glass("sx_canal") == "green" and int(l.book().depth) == 1, "station: open")
	w.close_all_menus()
	get_tree().paused = false
	var xp := Pay.grown(After.began)
	await _reload("station, cards")
	check(xp >= 0 and await ride_on("punch", func(): return w.top_menu() is LineCards, 3000), "station: loaded at the tube, it asks again")
	check(int(l.book().depth) == 1 and l.stop == null, "station: nobody has to be beaten twice")
	check(await ride_on("punch", func(): return at_doors() and l.sec == 3, 3000, func(): return "ride"), "station: and it goes on in section 3")
	check(int(l.book().through) == 0, "station: an empty bag is no THROUGH")
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	# the sheet of a service that was left at a station
	GameState.after.line["leave"] = true
	await w.change_room("sx_salt", "x:300")
	await quiet_moment()
	l.book()["leave"] = true
	w.autosave()
	await close_and_load()
	check(await until(func(): return room() != null and room().room_id == "sx_landing" and not w.transitioning, 900), "station: closed at the sheet, he wakes in the landing")
	await quiet_moment()
	await w.change_room("sx_salt", "x:300")
	await quiet_moment()
	w.autosave()
	await close_and_load()
	await frames(60)
	check(room().room_id == "sx_salt", "station: whoever only visits stays there")
	GameState.room = "sx_bore"
	GameState.spawn = "x:900"
	SaveService.save_game()
	await close_and_load()
	check(await until(func(): return room() != null and room().room_id == "sx_landing" and not w.transitioning, 900), "station: nobody wakes in the bore")
	await quiet_moment()
	tidy("station")

## A service closes the street, and in a closed street no thing and no door answers: the mail car with the first letters has to offer itself,
## to ACTION, PUNCH and KICK. Twelve lamps, the roof and the wedding hang on it.
func _mailcar() -> void:
	for with in (["interact", "punch", "kick"] if OS.get_environment("WITH") == "" else [OS.get_environment("WITH")]):
		await _landing({"level": 20}, {"services": 4, "seen": ["check"]}, ["sx_lift", "act4_welcomed", "calls_told", "bt_open", "bt_met", "sx_mail_wait", "sx_salt_seen", "sx_salt_open", "sx_canal_seen"])
		var book := {"list": 1, "card": 1, "phone": 1, "salt": 2, "off": 10, "m25": 1, "m50": 1, "m75": 1}
		GameState.after["story"] = book
		var there := func(): return room() != null and room().offers.any(func(o): return o.id == "mailcar")
		await _begin("sx_canal")
		check(not there.call(), "mailcar, %s: not while Miss Reed is there" % with)
		check(await ride_on("punch", there, 16000), "mailcar, %s: once she has opened the station it offers itself" % with)
		check(l.service and room().closed and "mail car" in Story.objective_text(), "mailcar, %s: in the middle of a service, and he is told (%s)" % [with, Story.objective_text()])
		if with == "kick":                     # closed and opened again at this very moment
			await _reload("mailcar, cards")
			book = GameState.after.story
			check(await until(there, 600), "mailcar: after loading it still does (%s)" % str([l.step, l.sec, room().room_id, nico().position.round(), Story.busy, room().cutscene, room().combat_active(), GameState.has_flag("sx_canal_open"), book.get("canal"),
				After.parts.callers._zone, After.parts.callers._offered, room().offers.map(func(o): return o.id), l._black, w.transitioning]))
		check(await press_at("mailcar", with), "mailcar, %s: he stands before it" % with)
		check(await until(func(): return int(book.get("canal", 0)) == 1, 90), "mailcar, %s: the button opens it" % with)
		var calm := [0]
		check(await until(func():
			calm[0] = calm[0] + 1 if not Story.busy and not room().cutscene and not w.dialogue.active else 0
			return calm[0] > 20, 5000), "mailcar, %s: the scene comes to its end" % with)
		check(GameState.has_key("mailbag") and After.parts.story.letter("found", 1) and not GameState.has_flag("sx_mail_wait"), "mailcar, %s: the bag, and the first letter" % with)
		check(l.service and not there.call() and not "mail car" in Story.objective_text(), "mailcar, %s: and the service goes on (%s)" % [with, Story.objective_text()])
		check(l.doors.can_come("mail", ["sort"]) or l.doors.can_come("mail", []), "mailcar, %s: from now on there is mail behind a door" % with)
		check(await ride_on("punch", func(): return at_doors() and l.sec == 3, 6000, func(): return "ride"), "mailcar, %s: through the tube to the next doors" % with)
		l.give_up()
		await press_sheet("stay")
		await until(func(): return not last_home.is_empty(), 900)
		await quiet_moment()
	tidy("mailcar")

# ---------------------------------------------------------------- how it can end
func _down(where: String, half: Dictionary, cash: int) -> void:
	floor_him()
	check(await until(func(): return w.hud.get_children().any(func(c): return c.get_script() == After.parts.landing.Tag), 1200), where + ": he wakes with a label")
	god = true
	await frames(30)
	check(room().room_id == "sx_landing" and nico().hp == nico().max_hp and absf(nico().position.x - 604.0) < 12.0, where + ": on the bench, in full health")
	await snap("label")
	check(await until(func(): return w.top_menu() is ResultSheet, 1500), where + ": the sheet")
	check(GameState.cash - cash == half.cash and w.top_menu().data.cash == half.cash, where + ": half of the bag was in his pockets ($%d, %s)" % [GameState.cash - cash, half])
	await until(func(): return w.top_menu().done(), 300)
	await snap("sheet")
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy(where)

func _ko() -> void:
	await _landing({}, {"services": 2, "seen": ["check"], "labels": 0}, OPEN)
	var deaths := int(GameState.stats.get("deaths", 0))
	await _begin()
	check(await ride_on("punch", func(): return at_doors() and int(l.book().stop) == 1, 9000), "ko: one stop is done")
	check(await ride_on("punch", func(): return l.stop != null and l._black == null and l.step == "stop", 2000), "ko: in the second")
	await frames(90)
	if l.bag.empty():                    # the first door was one to rest behind
		l.bag.add(2.0, 1)
	var half: Dictionary = l.bag.whole(0.5)
	check(half.cash > 0, "ko: there is something in the bag")
	await _down("ko", half, GameState.cash)
	check(int(l.ever().services) == 3 and int(l.ever().labels) == 1, "ko: it counts as a service, one label")
	check(int(GameState.stats.get("deaths", 0)) == deaths, "ko: and as no defeat")
	check(l.records.on.is_empty() and not l.book().on, "ko: the records are over")
	# three times in a row
	last_home = {}
	await _begin()
	check(await ride_on("punch", func(): return l.stop != null and l._black == null and l.step == "stop", 2000), "ko: again")
	await _down("ko, again", l.bag.whole(0.5), GameState.cash)
	check(int(l.ever().labels) == 2, "ko: another label")

## IT'S PAST EIGHT, HONEY has him on his feet once: then nothing is over, and the next time he does lie.
func _ko_caught() -> void:
	await _landing({}, {"services": 2, "seen": ["check"]}, OPEN)
	await _begin()
	l.records.put_on("mother")
	check(await ride_on("punch", func(): return l.stop != null and l._black == null and l.step == "stop", 2000), "caught: in a stop")
	await frames(60)
	var stop: Node = l.stop
	floor_him()
	check(await until(func(): return l.records.spent.has("mother"), 600), "caught: the record is asked first")
	god = true                           # floor_him() has taken it from him, and the rest of this stop is not what is tested here
	await frames(120)
	check(l.service and l.stop == stop and not nico().dead and nico().hp > 0, "caught: he stands, and the stop goes on (%d)" % nico().hp)
	check(await ride_on("punch", func(): return at_doors() and int(l.book().stop) == 1, 9000), "caught: and he can win it")
	check(int(l.ever().get("labels", 0)) == 0, "caught: no label")
	check(l.records.spent.has("mother") and l.book().rec.spent == ["mother"], "caught: she is used up, also in a saved game")
	check(await ride_on("punch", func(): return l.stop != null and l._black == null and l.step == "stop", 2000), "caught: in the next one")
	await _down("caught, the second time", l.bag.whole(0.5), GameState.cash)
	check(int(l.ever().labels) == 1, "caught: only once")

func _ko_guard() -> void:
	await _landing({}, {"services": 2}, ["sx_salt_seen"])
	await _begin("sx_salt")
	await until(func(): return not room().cutscene and not w.dialogue.active, 1500)
	await frames(60)
	await _down("guard", l.bag.whole(0.5), GameState.cash)
	check(l.glass("sx_salt") == "amber" and l.last_from() == "sx_salt", "guard: he is still there, and the board stands on him")
	last_home = {}
	await _begin("sx_salt")
	check(l.stop.kind == "guardian", "guard: straight to him, no three stops before")
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("guard, left")

## He gives up because he can hardly stand, and they do not stop striking while it gets dark.
func _leave_low() -> void:
	await _landing({}, {"services": 2, "seen": ["check"]}, OPEN)
	await _begin()
	await ride_on("punch", func(): return l.stop != null and l._black == null and l.step == "stop", 2000)
	await frames(60)
	l.bag.add(10.0, 4)
	god = false
	nico().hp = 2
	l.give_up()
	for i in 45:
		if room() != null and nico() != null:
			nico().receive_hit(room().hazard_actor, {"power": 0.0, "kb": 60, "launch": 110, "knockdown": true, "unblockable": true, "hitstun": 20}, 60.0, 1)
		await get_tree().physics_frame
	god = true
	await press_sheet("stay")
	check(await until(func(): return not last_home.is_empty(), 900), "leave_low: it ends")
	check(last_home.get("how", "") == "left" and int(last_home.get("tickets", 0)) == 2, "leave_low: he has left, with half of the bag (%s)" % last_home)
	await quiet_moment()
	tidy("leave_low")

## The drill of the timetable outside any service, on an evening on which a service has already ended: he goes down in it.
func _drill_ko() -> void:
	await _landing({"level": 24}, {"services": 6, "seen": ["check"]}, OPEN + ["sx_day"])
	await _begin()
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("drill_ko, before")
	await w.change_room("sx_sea", "x:900")
	await quiet_moment()
	After.parts.arthur.drill(room())
	check(await until(func(): return l.stop is LinePlatform and l.stop.mode == "drill", 1200), "drill_ko: the drill, without a service")
	await frames(120)
	floor_him()
	check(await until(func(): return After.job == null, 900), "drill_ko: he goes down, and it is over")
	god = true
	await frames(90)
	check(not nico().dead and nico().hp > 0 and nico().state != "knockdown", "drill_ko: he is on his feet (%s, %d)" % [nico().state, nico().hp])
	await quiet_moment()
	tidy("drill_ko")

func _leave() -> void:
	await _landing({}, {"services": 2, "seen": ["check"]}, OPEN)
	await _begin()
	check(l.quit_word() != "" and l.quit_ask().contains("Half"), "leave: the pause menu says what it costs")
	l.give_up()                                              # before the doors
	await press_sheet("go")
	check(await until(func(): return w.top_menu() is LineBoard, 900), "leave: ANOTHER SERVICE opens the board")
	w.top_menu()._choose(false)
	await quiet_moment()
	tidy("leave, doors")
	last_home = {}
	await _begin()
	await ride_on("punch", func(): return l.stop != null and l._black == null and l.step == "stop", 2000)
	await frames(100)
	l.give_up()
	await press_sheet("stay")
	check(await until(func(): return not last_home.is_empty(), 900) and last_home.how == "left", "leave: in the middle of a stop")
	await quiet_moment()
	tidy("leave, stop")
	# up the 41 steps, once there is a hatch
	GameState.set_flag("sx_hatch")
	last_home = {}
	await _begin("sx_salt")
	l._step("cards")
	l.book()["stop"] = 3
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("leave, hatch")

## Leaving costs half of the bag, and once: not a second time before the screen is black. And a bag that is on its way up is his: nobody
## can leave the line meanwhile and lose half of it.
func _leave_once() -> void:
	for way in ["left", "home"]:
		await _landing({}, {"services": 2, "seen": ["check"]}, OPEN)
		await _begin()
		l.bag.add(20.0, 4)
		var had: Dictionary = l.bag.whole()
		check(l.quit_word() != "" and had.cash > 0, "leave once, %s: he has a bag, and may leave" % way)
		if way == "left":
			l.give_up()
		else:
			l._home(l.run)
		var again := false
		for i in 600:
			if w.top_menu() is ResultSheet:
				break
			if w.can_open_menu() and l.quit_word() != "":
				again = true
				l.give_up()
			await frames(1)
		check(not again, "leave once, %s: the pause menu does not offer it again on the way out" % way)
		check(await until(func(): return w.top_menu() is ResultSheet, 900), "leave once, %s: the sheet" % way)
		var said: Dictionary = (w.top_menu() as ResultSheet).data
		var part := 0.5 if way == "left" else 1.0
		check(absi(int(said.cash) - roundi(had.cash * part)) <= 1 and int(said.tickets) == ceili(had.tickets * part), "leave once, %s: $%s of $%s, %s of %s tickets" % [way, said.cash, had.cash, said.tickets, had.tickets])
		await press_sheet("stay")
		await until(func(): return not last_home.is_empty(), 900)
		await quiet_moment()
		tidy("leave once, " + way)

## The third door of a section leads onto the platform of the next station, once that is open.
func _station_stop() -> void:
	await _landing({"level": 30}, {"services": 7, "seen": l.doors.rows().keys(), "lost": FOUND}, OPEN)
	await _begin("sx_salt")
	l.book()["stop"] = 2
	l.book()["hand"] = ["check", "gate", "trunks"]
	l.book()["took"] = ["phone", "tide"]
	l._no_signs()
	await frames(4)                      # the hand before it has to notice that it is over
	l._ride(l.run)
	check(await until(at_doors, 900), "station_stop: the third hand")
	check(await ride_on("kick", func(): return l.stop != null and l._black == null and l.step == "stop", 2000), "station_stop: in")
	check(room().room_id == "sx_canal" and l.stop.part_name == "P" and l.stop.ox == 570.0, "station_stop: TICKET CHECK on the platform of Canal Low Level")
	check(l._kinds == LineDoors.KINDS.sx_canal, "station_stop: with the people of that station")
	var there := room()
	check(await ride_on("kick", func(): return l.stop is LinePlatform and l._black == null, 9000), "station_stop: and the platform follows")
	check(room() == there, "station_stop: nothing is loaded in between")
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("station_stop")

## Lamplight Pier leads round into the loop; five sections without sending.
func _loop() -> void:
	await _landing({"level": 26}, {"services": 11, "seen": l.doors.rows().keys(), "lost": FOUND, "heat": 2}, OPEN + ["sx_day"])
	await _begin("sx_sea", 2)
	check(l.sec == 5 and LineDoors.stops(5) == 4 and l.doors.mood(5) == "deep", "loop: under the sea, one stop more")
	check(room().vis.mood == "deep", "loop: the deep picture (%s)" % room().vis.mood)
	check(l.dodging() and l.heat == 2, "loop: people without a ticket")
	check(await ride_on("punch", func(): return l.stop is LinePlatform, 30000), "loop: four stops")
	check(room().room_id == "sx_salt", "loop: and it comes out before Salt Street")
	check(rode_by.size() == 4 or "moles" in rode_by, "loop: four doors, or a hole that saves him the rest (%s)" % [rode_by])
	check(await ride_on("punch", func(): return w.top_menu() is LineCards, 12000), "loop: at the tube")
	var had: Dictionary = l.bag.whole()
	check(await ride_on("punch", func(): return at_doors() and l.sec == 6, 3000, func(): return "ride"), "loop: RIDE ON")
	check(int(l.book().through) == 1 and l.bag.whole() == had and LineBag.times(l.bag.through()) == "x1.2", "loop: nothing sent, x1.2")
	check(room().vis.mood == "wet", "loop: section six is wet")
	# round the pier: heat
	l._no_signs()
	await frames(4)
	l.book()["stop"] = 3
	l._new_section(8)
	l.book()["step"] = "platform"
	l._ride(l.run)
	check(await ride_on("punch", func(): return w.top_menu() is LineCards, 14000), "loop: Lamplight Pier again")
	check(await ride_on("punch", func(): return at_doors() and l.sec == 9, 3000), "loop: SEND IT UP, RIDE ON")
	check(l.heat == 3 and int(l.book().through) == 0 and l.bag.empty(), "loop: one hotter, the bag is safe")
	check(int(l.ever().heat) == 3, "loop: and the board knows")
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("loop")

func _day() -> void:
	await _landing({"level": 26}, {"services": 11, "seen": l.doors.rows().keys(), "lost": FOUND}, OPEN)
	await _begin("sx_sea")
	check(l.sec == 4 and l.stop is LinePlatform, "day: before Opening Day a service from the pier is one platform long")
	check(await ride_on("punch", func(): return w.top_menu() is ResultSheet, 16000), "day: then the bag goes home by itself")
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	check(last_home.how == "home" and last_home.cash > 0, "day: with the bag (%s)" % [last_home])
	await quiet_moment()
	tidy("day")
	# from the landing to the pier in one breath: a lamp
	GameState.after["line"] = {"from": "landing", "depth": 6}
	l.sec = 4
	l._milestones("sx_sea")
	check(GameState.has_flag("sx_through") and GameState.has_flag("sx_depth6"), "day: the lamps of the whole line and of depth six")
	for i in 3:
		l._pay_stop("hush", l.doors.info("hush"), {"coins": 3, "asleep": 5}, 3.0)
	check(GameState.has_flag("sx_asleep"), "day: three times five asleep")
	l._pay_stop("lost", l.doors.info("lost"), {"coins": 2, "found": "trainee"}, 2.0)
	check(not GameState.has_flag("sx_lost10"), "day: he had been found before")
	GameState.after.line_ever["lost"] = FOUND.slice(0, 9)
	l._pay_stop("lost", l.doors.info("lost"), {"coins": 2, "found": "trainee"}, 2.0)
	check(GameState.has_flag("sx_lost10") and GameState.has_flag("sx_lost5"), "day: the tenth")
	l._no_signs()
	l._put_away()
	After.lamps.look()
	check(After.lamps.burns("sx_through") and After.lamps.burns("sx_asleep") and After.lamps.burns("sx_lost10"), "day: and they burn")

## Whoever does nothing: the doors wait, a stop ends him, and he wakes on the bench.
func _idle() -> void:
	await _landing({"level": 16}, {"services": 1, "seen": ["check"]})
	await _begin()
	await frames(900)
	check(at_doors(), "idle: nobody hurries him before the doors")
	l.signs.cards[0].row.id = "check"          # whatever was dealt: a stop where somebody comes for him, not one that simply ends
	l.signs.take("check")
	god = false
	check(await until(func(): return l.step == "stop" and l._black == null, 600), "idle: in a stop")
	check(await until(func(): return not l.service or w.top_menu() is ResultSheet or w.hud.get_children().any(func(c): return c.get_script() == After.parts.landing.Tag), 9000), "idle: standing still ends")
	god = true
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("idle")

func _ten(level: int) -> void:
	await _landing({"level": level}, {"services": 3, "seen": ["check"]}, OPEN + ["sx_day"])
	var nodes := 0
	for n in 10:
		last_home = {}
		var from: String = ["sx_salt", "landing", "sx_sea", "sx_canal", "sx_kettle"][n % 5]
		l.begin(from, 0)
		# one section each: the doors in turn, then home
		var ok: bool = await ride_on(["punch", "kick"][n % 2], func(): return w.top_menu() is ResultSheet, 24000, func(): return "home", n % 3)
		check(ok, "ten: service %d from %s ends (%s, %s)" % [n + 1, from, l.step, l.book().get("hand")])
		if not ok:
			break
		await press_sheet("stay")
		check(await until(func(): return not last_home.is_empty(), 900) and last_home.cash > 0, "ten: with a bag")
		await quiet_moment()
		tidy("ten, %d" % (n + 1))
		check(l.get_child_count() == 0 and w.get_children().filter(func(c): return c is LineDoors.Signs).is_empty(), "ten: no node is left behind (%d)" % l.get_child_count())
		if n == 1:
			nodes = get_tree().get_node_count()
	check(int(l.ever().get("services", 0)) == 13, "ten: thirteen services")
	check(get_tree().get_node_count() < nodes + 80, "ten: the tree does not grow (%d, %d)" % [nodes, get_tree().get_node_count()])

func _ten18() -> void:
	await _ten(18)

func _ten30() -> void:
	await _ten(30)

## What a minute of a service pays: `sections` of them with the bot, and the clock of the game.
func _measure(hot: int, button: String, sections: int) -> void:
	await _landing({"level": 20}, {"services": 9, "seen": l.doors.rows().keys(), "lost": FOUND, "heat": 6}, OPEN + ["sx_day"])
	var t0 := Engine.get_physics_frames()
	_since = t0
	clock = []
	l.begin("landing", hot)
	var level := GameState.level
	check(await ride_on(button, func(): return w.top_menu() is LineCards and l.sec == sections, 40000, func(): return "ride"), "pays: %d sections" % sections)
	var mins := (Engine.get_physics_frames() - t0) / 3600.0
	var bag: Dictionary = l.bag.whole()
	var bar := float(GameState.xp_needed(level))
	var fights := float(Pay.grown(After.began))
	print("NOTE pays: heat %d, %s: %.1f min, bag %.1f %% + fights %.1f %% = %.1f %% of the bar a minute, $%.0f a minute, %.1f tickets a minute (%s)" % [hot, button, mins, bag.xp / bar / mins * 100.0,
		fights / bar / mins * 100.0, (bag.xp + fights) / bar / mins * 100.0, bag.cash / mins, bag.tickets / mins, clock])
	await ride_on(button, func(): return w.top_menu() is ResultSheet, 3000, func(): return "home")
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()

func _pays() -> void:
	await _measure(0, "punch", 2)

func _pays_kick() -> void:
	await _measure(0, "kick", 1)

func _pays_hot() -> void:
	await _measure(5, "punch", 2)

func _pays_hot_kick() -> void:
	await _measure(5, "kick", 1)

# ---------------------------------------------------------------- the board, the ways
func _board() -> void:
	await _landing({}, {"services": 3})
	InputPrompts.kind = "touch"
	check(await ask("sx_board", 0), "board: he can get at it")
	check(await until(func(): return w.top_menu() is LineBoard, 300), "board: it opens")
	await frames(20)
	var m: LineBoard = w.top_menu()
	await screen(m, "board, first evening")
	check(m.heat_label == null and m.at == "landing" and l.wrapped(), "board: no heat yet, and one station in brown paper")
	m.pick("sx_salt")
	check(m.start.disabled, "board: nobody has been there")
	await snap("board_first")
	m._choose(false)
	await quiet_moment()
	for f in OPEN + ["sx_day"]:
		GameState.set_flag(f)
	GameState.set_flag("sx_sea_open", false)
	l.ever()["heat"] = 4
	check(await ask("sx_handcar", 0), "board: and at the handcar")
	await until(func(): return w.top_menu() is LineBoard, 300)
	await frames(20)
	m = w.top_menu()
	check(m.at == "sx_sea" and l.glass("sx_sea") == "amber", "board: it stands on the guardian who waits")
	for i in 6:
		m.hotter(1)
	check(m.heat == 4 and m.steps[1].disabled, "board: as hot as he has earned, and no hotter")
	await screen(m, "board, late")
	await snap("board_late")
	m._born = -9999
	m.pick("sx_canal")
	check(w.top_menu() == m, "board: the first touch chooses")
	m.pick("sx_canal")
	check(await until(func(): return l.service, 60), "board: the second one starts")
	check(l.sec == 3 and l.heat == 4, "board: behind Canal Low Level, at heat 4")
	await ride_on("punch", at_doors, 2000)
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("board")

func _ways() -> void:
	await _landing({}, {"services": 3}, ["sx_lift", "act4_done"])
	last_home = {}
	nico().position = Vector2(60, 281)
	steer(Vector2.LEFT)
	check(await until(func(): return l.service, 300), "ways: whoever walks out in the west rides from the landing")
	steer(Vector2.ZERO)
	await ride_on("punch", at_doors, 2000)
	check(l.sec == 1 and l.objective().contains("Salt Street"), "ways: he knows where he is going (%s)" % l.objective())
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	check(l.pause_card().get("text", "") != "" and l.lamp_way({}).has("do"), "ways: a card in the pause menu, a way on the map")
	GameState.set_flag("sx_lift", false)
	check(l.pause_card().is_empty() and str(l.lamp_way({}).get("says", "")) != "", "ways: before the lift the map says the next step (%s)" % str(l.lamp_way({}).get("says", "")))
	check(l.station_name("sx_kettle") == l.words("wrapped"), "ways: nobody says Kettle Street too early")
	tidy("ways")

## The four letters that do not lie in a sack.
func _wake() -> void:
	await _landing({}, {"services": 6})
	check(not l.letter_in("tea"), "letters: before the mail car there are none")
	GameState.after["story"] = {"canal": 1, "found": 1}
	check(l.letter_in("tea") and l.letter_in("hush") and not l.letter_in("check"), "letters: tea, lost, senior, hush")
	check(l.letter_in("mail") and "mk_letter" in l.doors.card("mail").marks, "letters: and THE MAIL, with a mark on its door")
	l.service = true
	l.sec = 2
	l._pay_stop("tea", l.doors.info("tea"), {"coins": 0, "letter": true}, 0.0)
	check(not l.letter_in("tea") and not l.letter_in("lost") and not l.letter_in("mail"), "letters: one in a section")
	l.sec = 3
	check(not l.letter_in("tea") and l.letter_in("lost"), "letters: never twice in the same place")
	l._pay_stop("mail", l.doors.info("mail"), {"coins": 2, "letter": true}, 2.0)
	l.sec = 4
	l.book()["letters"] = [3, 1]
	check(l.letter_in("mail"), "letters: but in every sack, until all are found")
	l.sec = 3
	l.book()["letters"] = [2, 1]
	l._pay_stop("lost", l.doors.info("lost"), {"coins": 2, "letter": true}, 2.0)
	l.sec = 4
	check(not l.letter_in("hush") and not l.letter_in("mail") and not "mk_letter" in l.doors.card("mail").marks, "letters: two in a service")
	GameState.after.story["found"] = 2047
	GameState.after["line"] = {}
	check(not l.letter_in("hush") and not l.letters_missing(), "letters: when all are found there are none")
	l._put_away()

## Photographs of the moments that matter.
func _looks() -> void:
	await _landing({"level": 22}, {"services": 6, "seen": l.doors.rows().keys().filter(func(k): return k != "whale")}, OPEN)
	GameState.after["story"] = {"canal": 1, "found": 1}
	await _begin("sx_salt")
	l._no_signs()
	l.book()["hand"] = ["mail", "whale", "senior"]
	l.book()["road"] = true
	l.bag.add(7.0, 4)
	l.book()["through"] = 2
	await frames(4)
	l._ride(l.run)
	await until(at_doors, 900)
	await frames(130)
	await snap("doors_wet")
	l.signs.take("mail")
	await until(func(): return l._black != null, 100)
	await frames(16)
	await snap("sign_in_the_dark")
	await until(func(): return l.stop != null and l._black == null, 600)
	await frames(24)
	await snap("stop_begins")
	check(await ride_on("punch", func(): return l.step == "stop" and l.show_ != null and l.show_._arrow or int(l.book().get("stop", 0)) == 1, 9000), "looks: a stop is over")
	await frames(16)
	await snap("clear")
	l.run += 1
	l._drop_stop()
	l._no_signs()
	l._step("cards")
	l._ride(l.run)
	await ride_on("punch", func(): return w.top_menu() is LineCards, 2000)
	await frames(20)
	await snap("cards")
	await screen(w.top_menu(), "the three cards")
	w.top_menu()._born = -9999
	w.top_menu()._choose("send")
	await frames(34)
	await snap("tube")
	await until(at_doors, 900)
	l.give_up()
	await press_sheet("stay")
	await until(func(): return not last_home.is_empty(), 900)
	await quiet_moment()
	tidy("looks")
