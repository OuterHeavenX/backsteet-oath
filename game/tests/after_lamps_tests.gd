extends "res://tests/after_base.gd"
## The hundred lamps: what lights each of them, what is said when one goes on, the strings over the streets, the way to a dark one, the
## map at 0, 28 and 100. (The brass key and the night stripes: after_unit_tests, parts key and stripes.)

const PARTS := ["each", "plates", "strings", "ways", "fare", "city", "small", "once", "on_the_way", "steady"]

## Makes the condition of a lamp true, and nothing else.
func _earn(cond: String) -> void:
	for t in cond.split("&"):
		t = t.strip_edges()
		if t.begins_with("quest:"):
			var q := t.substr(6).split("=")
			GameState.quests[q[0]] = {"state": q[1], "step": 0, "data": {}}
		elif t.begins_with("gear:"):
			GameState.give_gear(t.substr(5))
		else:
			GameState.set_flag(t)

func _each() -> void:
	await evening("oq_kettle", "x:700", {"list": false})
	var l: Node = After.lamps
	var all: Array = l.list()
	check(all.size() == 100, "each: a hundred lamps (%d)" % all.size())
	GameState.quests.clear()
	GameState.gear.clear()
	for f in ["act4_done", "ladder_champion"]:
		GameState.set_flag(f, false)
	check(l.look().is_empty() and l.count() == 0, "each: nothing burns before Eli has found the list")
	GameState.set_flag("lamp_list")
	var at_once: Array = l.look()
	check(at_once == ["job_diner", "job_runner"], "each: two burn the moment the list is there (%s)" % ", ".join(at_once))
	GameState.set_flag("act4_done")
	var pier: Array = l.look()
	check(pier.size() == 12 and pier.all(func(id): return str(id).begins_with("pier_")) and Pay.have() == 6, "each: the twelve of the pier come together, and bring no tickets (%d, %d)" % [pier.size(), Pay.have()])
	var wrong: Array = []
	for lamp in all:
		if l.burns(lamp.id):
			continue
		var before: int = l.count()
		var had := Pay.have()
		_earn(l.condition(lamp))
		var now: Array = l.look()
		if now != [lamp.id] or l.count() != before + 1 or Pay.have() != had + 3 or int(l.burning()[lamp.id]) != before + 1:
			wrong.append("%s lights %s" % [lamp.id, now])
	check(wrong.is_empty(), "each: what is asked for lights this one lamp and no other, for three tickets (%s)" % "; ".join(wrong))
	check(l.count() == 100 and l.look().is_empty(), "each: then all hundred burn, once each (%d)" % l.count())
	GameState.from_dict(JSON.parse_string(JSON.stringify(GameState.to_dict())))
	check(l.count() == 100 and int(l.burning()["sx_depth6"]) == 100, "each: they burn on in the save, in their order")
	for place in l.own().places:
		check(l.of(place)[0] == l.of(place)[1] and l.of(place)[1] > 0, "each: %s is complete (%d of %d)" % [place, l.of(place)[0], l.of(place)[1]])
	GameState.after.erase("lamps")

## What the street shows when lamps go on: a plate for one, one plate for many, the map at twenty-five, the bus for nothing.
func _plates() -> void:
	await evening("bw_midway", "x:812", {"lamps": 22})
	var l: Node = After.lamps
	l.look()                                    # what the finished game of the tests has earned already
	l.told(l.untold())
	var n: int = l.count()
	GameState.set_flag("nc_canal_market_1")
	check(l.look() == ["nc_canal_market_1"] and l.untold().size() == 1, "plates: one is waiting to be told")
	check(await until(func(): return l.untold().is_empty() and w.hud.job.plate_t > 0.0, 400), "plates: the plate comes up in the street")
	await frames(20)
	check(w.hud.job.plate_t > 1.5, "plates: it hangs there for a while (%.2f)" % w.hud.job.plate_t)
	check(After.start(After.parts.calls) and w.hud.job.plate_t <= 0.3, "plates: a job begins, and it makes way for the counter of the job (%.2f)" % w.hud.job.plate_t)
	After.drop()
	await frames(30)
	l.told(l.untold())
	for id in ["nc_uptown_1", "nc_uptown_2", "nc_uptown_3"]:
		GameState.set_flag(id)
	l.look()
	check(l.count() == n + 4 and l.untold().size() == 3, "plates: three at once wait together")
	check(await until(func(): return l.untold().is_empty(), 900), "plates: they share one plate")
	# the milestone: the count is brought to twenty-four, the next one is the twenty-fifth
	GameState.after.lamps = {}
	for i in 24:
		GameState.after.lamps[l.list()[99 - i].id] = i + 1
	l._marks.clear()
	GameState.set_flag("lamp_seen_25", false)
	GameState.after.get("prizes", {}).erase("pass")
	GameState.set_flag("nc_floodgate_1")
	for q in GameState.quests.keys():
		if l.list().any(func(x): return ("quest:%s=done" % q) in l.condition(x)):
			GameState.quests[q].state = "active"
	GameState.set_flag("act4_done", false)
	GameState.after.lamps["job_diner"] = 25
	GameState.after.lamps["job_runner"] = 26
	GameState.after.lamps.erase(l.list()[99].id)
	GameState.after.lamps.erase(l.list()[98].id)
	check(l.count() == 24, "plates: twenty-four burn (%d)" % l.count())
	l.look()
	check(l.count() >= 25 and GameState.has_prize("pass") and w.bus_fare() == 0, "plates: the twenty-fifth brings the pass of the night bus (%d)" % l.count())
	check(await until(func(): return w.top_menu() is LampMenu, 2000), "plates: and the map opens by itself")
	var m = w.top_menu()
	if m is LampMenu:
		check(m.milestone == 25, "plates: it shows the twenty-five")
		await frames(30)
		m.hurry()
		m.close()
	await frames(30)
	check(GameState.has_flag("lamp_seen_25") and not await until(func(): return w.top_menu() is LampMenu, 600), "plates: once")

## A string over every street: as many bays burn as the district has lamps, and none where none belongs.
func _strings() -> void:
	var l: Node = After.lamps
	var streets := 0
	for id in Content.rooms:
		var rd: Dictionary = Content.room(id)
		var where := LampStrings.place_of(id)
		if where == "":
			check(rd.get("kind", "") == "interior" or rd.has("after") or id in LampStrings.rules().get("none", []) or not l.own().places.has(rd.district), "strings: %s has none for a reason" % id)
			continue
		streets += 1
		var seen: Array = []
		for k in [0, 1, 1000]:
			GameState.reset_new_game()
			await evening(id, "x:%d" % int(rd.width * 0.5), {"lit": l.in_place(where).slice(0, k).map(func(x): return x.id)})
			GameState.set_flag("act4_done", false)
			var s: LampStrings = null
			for c in room().get_children():
				if c is LampStrings:
					s = c
			if s == null:
				seen.append(-1)
				continue
			seen.append(s.want())
			if k == 1000:
				check(s._tex != null and s.bays == int(room().width / LampStrings.BAY), "strings: %s has its picture, %d bays" % [id, s.bays])
				check(s.y > 0.0 and s.y < 120.0, "strings: %s hangs high" % id)
		check(seen.size() == 3 and seen[0] >= 0.0 and seen[0] <= seen[1] and seen[1] < seen[2] and seen[2] >= 1.0, "strings: %s gets lighter with its district (%s)" % [id, seen])
	check(streets >= 20, "strings: %d streets have one" % streets)

## The button beside a dark lamp leads somewhere, for every lamp, as soon as its part of the evenings is open.
func _ways() -> void:
	await evening("oq_kettle", "x:700", {"lit": []})
	var l: Node = After.lamps
	for f in ["bt_open", "sx_lift", "calls_told", "sx_hatch"]:
		GameState.set_flag(f)
	GameState.after["story"] = {"found": 4095, "given": 0, "card": 1, "phone": 1, "canal": 1}
	for x in l.list():
		check(Content.room(str(x.go[0])).size() > 0 if x.has("go") else true, "ways: %s sends him to a room that exists" % x.id)
		if str(x.id).substr(0, 3) in l.HEADS:
			continue                       # their parts know the way: after_board, after_evening, after_service, after_opening
		var way: Dictionary = l.way(x)
		check(way.has("text") and way.do is Callable and str(way.text).length() <= 24, "ways: %s has a button (%s)" % [x.id, way.get("text", "")])
	GameState.cash = 10
	var x: Dictionary = l.lamp("job_escort")
	l.open_map("canal_market")
	await frames(20)
	l.way(x).do.call()
	check(await until(func(): return room() != null and room().room_id == str(x.go[0]) and not w.transitioning, 900), "ways: the bus takes him there")
	check(GameState.cash == 10 - w.bus_fare() and w.top_menu() == null and absf(nico().position.x - float(x.go[1])) < 60.0, "ways: for his two dollars, to the very door (%d)" % GameState.cash)
	GameState.cash = 1
	l.bus("oq_kettle")
	await frames(30)
	check(room().room_id == str(x.go[0]), "ways: without two dollars he stays")

## Every button that calls the bus says what the driver gets, and no other takes anything: in the street, at the lift and in the tent.
func _fare() -> void:
	var paid := [0]
	var count := func(_cash: int, delta: int): paid[0] -= mini(delta, 0)
	GameState.cash_changed.connect(count)
	var costs := func(words: String) -> int: return int(words.get_slice("$", 1)) if "$" in words else 0
	for where: String in ["oq_kettle", "sx_landing", "bw_bigtop"]:
		for more: Array in [[], ["sx_day"]]:
			for free: bool in [false, true]:
				GameState.reset_new_game()
				await evening(where, "x:440", {"lit": [], "cash": 500, "flags": ["bt_open", "bt_met", "sx_lift", "calls_told", "sx_hatch"] + more})
				GameState.after["story"] = {"found": 4095, "given": 0, "card": 1, "phone": 1, "canal": 1, "arthur": 2, "price": 1}
				if free:
					GameState.after["prizes"] = {"pass": 1}
				w.transitioning = true             # he pays, gets it back at once and stays: nobody drives here
				var rides := 0
				var buttons := []
				for x in After.lamps.list():
					var way: Dictionary = After.lamps.way(x)
					if way.has("do"):
						buttons.append([str(x.id), str(way.text), way.do])
				for card in After.pause_cards():
					if card.do.is_valid():         # (the mailbag only says for whom there is something left in it)
						buttons.append([str(card.text), str(card.get("sub", "")), card.do])
				for b in buttons:
					paid[0] = 0
					b[2].call()
					await frames(1)
					w.close_all_menus()
					rides += int(paid[0] > 0)
					check(paid[0] == costs.call(b[1]), "fare: %s from %s says '%s' and takes %d" % [b[0], where, b[1], paid[0]])
				check(buttons.size() >= 80 and (rides == 0 if free else rides > 30), "fare: from %s, pass %s: %d buttons, %d of them cost something" % [where, free, buttons.size(), rides])
				w.transitioning = false
	GameState.cash_changed.disconnect(count)
	# with one dollar in his pocket the map says why the bus does not come, and the cards in the pause are off
	await evening("oq_kettle", "x:440", {"lit": [], "cash": 1, "flags": ["bt_open", "bt_met", "sx_lift", "calls_told", "sx_hatch"]})
	After.lamps.open_map("line_4")
	await frames(20)
	var m: LampMenu = w.top_menu()
	m.hurry()
	check("$2" in m.go.text and m.says.text != MapMenu.POOR, "fare: the button on the map says '%s'" % m.go.text)
	m._go()
	await frames(5)
	check(w.top_menu() == m and m.says.text == MapMenu.POOR and GameState.cash == 1, "fare: without two dollars the map says '%s'" % m.says.text)
	w.close_all_menus()
	for cash in [1, 2]:
		GameState.cash = cash
		var cards: Array = After.pause_cards().filter(func(c): return "bus $" in str(c.get("sub", "")))
		check(cards.size() == 2 and cards.all(func(c): return c.off == (cash < 2)), "fare: %d cards of the pause with $%d" % [cards.size(), cash])
	# .. and so does the sheet at the stop: what is said on the street would lie behind it
	GameState.cash = 1
	GameState.bus_stops = {"oq_kettle": 1, "cm_gate": 1}
	w.open_bus()
	await frames(5)
	var stop := w.top_menu() as MapMenu
	check(stop != null and stop.says.text != MapMenu.POOR, "fare: the sheet at the stop")
	if stop != null:
		stop._ride("cm_gate")
		await frames(2)
		check(w.top_menu() == stop and stop.says.text == MapMenu.POOR and stop.says.is_visible_in_tree() and GameState.cash == 1, "fare: it says why, itself")
	w.close_all_menus()

## The map with nothing, with the twenty-eight of a finished game and with everything on it, in its three shapes.
func _city() -> void:
	for size in [Vector2i(1280, 720), Vector2i(1280, 960), Vector2i(2338, 1080)]:
		get_tree().root.size = size
		for n in [0, 28, 100]:
			await evening("oq_kettle", "x:700", {"lamps": n})
			GameState.set_flag("act4_done", false)      # nothing new lights while we look
			After.lamps.open_map()
			await frames(30)
			var m: LampMenu = w.top_menu()
			m.hurry()
			check(m.shape == {1280: "wide" if size.y == 720 else "tall", 2338: "long"}[size.x], "city: the shape for %s is %s" % [size, m.shape])
			for place in After.lamps.own().places:
				m.choose(place)
				await frames(2)
				check(m.buttons.size() == 0 or m.buttons.size() >= 3, "city: %s opens at %d lamps (%d buttons)" % [place, n, m.buttons.size()])
				for b in m.buttons:
					check(b.size.x >= 30.0 and b.size.y >= 30.0, "city: a lamp of %s is large enough to touch (%s)" % [place, b.size])
					break
				if not m.buttons.is_empty():       # ENTER goes from the map down to its lamps, and the arrows along all of them
					m.dots.grab_focus()
					await key("ui_accept")
					var many: int = m.buttons.size()
					var been := {}
					for i in many:
						await key("ui_left")               # he stands on the first dark one
					for i in many:
						been[get_viewport().gui_get_focus_owner()] = true
						await key("ui_right")
					check(m.buttons.size() == many and been.size() == many and been.keys().all(func(b): return b in m.buttons), "city: %s at %s: the arrows reach %d of %d lamps" % [place, size, been.size(), many])
					m._to_map()
			if n == 28:                            # E confirms in every menu, so it must not turn the page as well: R does, and Q goes back
				m.choose("old_quarter")
				m._to_map()
				await letter_key(KEY_R)
				var next: String = m.place
				check(next != "old_quarter", "city: R leads to the next district")
				await letter_key(KEY_E)
				check(not m.on_map and m.place == next, "city: E goes down to its lamps (%s)" % m.place)
				await letter_key(KEY_R)
				check(is_instance_valid(m) and w.top_menu() == m and m.place != next and m.on_map and not w.transitioning, "city: and from a lamp R leads on, nobody is on the bus")
				await letter_key(KEY_Q)
				check(m.place == next, "city: Q goes back")
			await screen(m, "city %s, %d lamps" % [size, n], false)
			m.close()
			await frames(6)
	get_tree().root.size = Vector2i(1280, 720)

## Two small things in the picture: from the roof the city shows a light for every lamp that burns, and in the tunnel the pennies glint
## one after the other, each once while he walks past.
func _small() -> void:
	for n in [28, 100]:
		CityLights._known = {}
		await evening("oq_roof", "x:320", {"lamps": n})
		GameState.set_flag("act4_done", false)      # nothing else lights while we look
		await frames(40)
		var c: CityLights = null
		for k in room().get_children():
			if k is CityLights:
				c = k
		check(c != null, "roof: the city is there")
		if c == null:
			continue
		var all: int = After.lamps.count()
		check(all >= n and c._dots.size() == all, "roof: %d lights for %d lamps" % [c._dots.size(), all])
		check(c._dots.all(func(d): return Rect2(0, 96, 640, 88).has_point(d.at)), "roof: every light lies in the city")
		var dark: int = c._dots.filter(func(d): return d.on > c._t).size()
		check(dark > 0 and dark < all, "roof: what is new comes on one after the other (%d still dark)" % dark)
		await frames(40 + c._new * CityLights.EACH)
		check(c._dots.all(func(d): return d.on <= c._t), "roof: in the end all of them burn")
		await snap("roof_%d" % n)
	await evening("oq_kettle", "x:700", {})
	check(not room().get_children().any(func(k): return k is CityLights or k is Pennies), "neither of them hangs in a street")
	await evening("sx_landing", "x:400", {})       # (whoever wakes up in the tunnel without a service is taken to the landing)
	await w.change_room("sx_bore", "x:1080")
	var p: Pennies = null
	for k in room().get_children():
		if k is Pennies:
			p = k
	check(p != null, "the pennies are there")
	if p == null:
		return
	var glints := []
	var before: Array = p._left.duplicate()
	steer(Vector2.RIGHT)
	for i in 150:
		await frames(1)
		for j in p._left.size():
			if p._left[j] == Pennies.LONG and before[j] == 0:
				glints.append(Pennies.AT[j])
		before = p._left.duplicate()
		if i in [16, 40]:
			await snap("penny_%d" % i)
	steer(Vector2.ZERO)
	check(glints.size() >= 4 and glints == glints.filter(func(x): return glints.count(x) == 1), "walking past, each glints once: %s" % [glints])
	var sorted := glints.duplicate()
	sorted.sort()
	check(glints == sorted, "one after the other")
	await frames(40)
	check(p._left.all(func(v): return v == 0), "and then it is quiet")
	tidy("small")

## In a call the strings are hung before the night falls: one string, one city over the roof, and no lantern burns while the power is out.
func _once() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 100})
	GameState.set_flag("calls_told")
	await ring("nc_cm_boats")
	var hung: Array = room().get_children().filter(func(c): return c is LampStrings)
	check(hung.size() == 1, "once: one string over the street of a call (%d)" % hung.size())
	check(hung.all(func(s): return int(s._lit) == 0), "once: and it is dark while all three breakers are off (%s)" % str(hung.map(func(s): return int(s._lit))))
	await evening("oq_roof", "x:300", {"lamps": 100})
	After.lamps.enter(room())
	check(room().get_children().filter(func(c): return c is CityLights).size() == 1, "once: the city shines once over the roof")

## A ride goes from room to room, and every one of them looks for lamps: what has gone on along the way is on the sheet at its end. What
## was lit before the ride and still waits for its plate does not belong there.
func _on_the_way() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 20})
	var l: Node = After.lamps
	check(await until(func(): return l.untold().is_empty(), 3000), "on the way: nothing is waiting any more")
	var dark: Array = l.list().filter(func(x): return not l.burns(x.id) and l.condition(x).is_valid_identifier()).map(func(x): return x.id)
	check(dark.size() >= 3, "on the way: three dark lamps for it (%d)" % dark.size())
	_earn(l.condition(l.lamp(dark[0])))
	var line: AfterPart = After.parts.line
	check(After.start(line) and l.untold() == [dark[0]], "on the way: a ride begins while the plate of what he did before is still waiting (%s)" % [l.untold()])
	_earn(l.condition(l.lamp(dark[1])))
	l.enter(room())
	check(l.burns(dark[1]), "on the way: the next room has seen what he has done")
	_earn(l.condition(l.lamp(dark[2])))
	After.finish(line, {"title": "T", "xp": 10, "cash": 5, "tickets": 1})
	await until(func(): return w.top_menu() is ResultSheet, 300)
	var m := w.top_menu() as ResultSheet
	check(m != null and m.data.lamps == [dark[2], dark[1]], "on the way: both of them are on the sheet, the old one is not (%s)" % [m.data.lamps if m else "no sheet"])
	await press_sheet("stay")
	check(After.job == null and l.untold() == [dark[0]], "on the way: only that one gets its plate in the street (%s)" % [l.untold()])

## Whoever has turned the flashes or the effects down sees no lamp stutter: it grows bright, over the street, behind a window.
func _steady() -> void:
	var was := [Settings.flash, Settings.effects]
	for set_to in [[1.0, "full"], [0.0, "full"], [1.0, "reduced"]]:
		Settings.flash = set_to[0]
		Settings.effects = set_to[1]
		var b := CallLamp.Bulb.new()
		var falls := [0, 0]
		var last := [0.0, 0.0]
		for n in 66:
			b.s = n / 60.0
			var now := [b._bright(), CallTwists.Panes.burning({"lit": float(n)})]
			for i in 2:
				falls[i] += int(now[i] < last[i] - 0.001)
				last[i] = now[i]
		b.free()
		var quiet: bool = set_to != [1.0, "full"]
		check(falls == [0, 0] if quiet else falls.min() > 0, "steady: %s it %s (%s)" % [set_to, "only grows" if quiet else "stutters first", falls])
		check(last[0] > 0.9 and last[1] > 0.9, "steady: %s and in the end it burns (%s)" % [set_to, last])
	Settings.flash = was[0]
	Settings.effects = was[1]
