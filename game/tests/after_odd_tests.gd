extends "res://tests/after_base.gd"
## The twelve odd calls (scripts/after/call_odd.gd, odd_<id>.gd) and what they leave behind (odds.gd). Each is played four times: with
## ACTION, with PUNCH alone, with KICK alone (the stick walks, the button does the rest) and by somebody who does nothing at all.

const PARTS := ["cat", "cat2", "fourteen", "fourteen2", "window", "window2", "reception", "reception2", "ida", "ida2", "stars", "stars2", "nothing", "nothing2",
	"toll", "toll2", "dog", "dog2", "glove", "glove2", "harold", "harold2", "hopscotch", "hopscotch2", "left", "again", "marks", "marks2", "marks3", "nights", "small", "restless"]

var took: Dictionary = {}            # how long each has taken, in seconds of play
var shots: Array = []                # [seconds, name] of the photographs still to be taken

func _one() -> OddCall:
	var c: Node = After.parts.calls
	return c.kind.it if c.kind != null and is_instance_valid(c.kind) else null

## Plays call `id` the way somebody with only `button` would ("" = nobody touches anything): he walks to whatever is offered or ringed,
## and presses it now and then.
func _solo(id: String, button: String, opts: Dictionary = {}) -> bool:
	var c: Node = After.parts.calls
	var k: CallKind = await ring("nc_odd_" + id, int(opts.get("heat", 0)))
	check(k != null and k.it != null, "%s: it begins" % id)
	if k == null:
		return false
	auto_dialogue = button != ""
	var t := 30
	var limit := int(opts.get("limit", 12000))
	while t < limit and c.state == "call":
		var o := _one()
		if o == null or room() == null:
			break
		for s in shots.duplicate():
			if t >= int(s[0] * 60.0):
				shots.erase(s)
				await snap(s[1])
		if button == "" or w.dialogue.active:
			steer(Vector2.ZERO)
			await frames(4)
			t += 4
			continue
		var at := _next_offer()
		var d := at - nico().position if at != Vector2.INF else Vector2.ZERO
		var still: bool = opts.get("still", false) or (id == "cat" and o._sat)
		if still and id == "cat":
			steer(Vector2.ZERO)
			await frames(6)
			t += 6
		elif not still and absf(d.x) > 14.0:
			steer(Vector2(signf(d.x), 0))
			await frames(3)
			t += 3
		else:
			steer(Vector2.ZERO)
			await frames(2)
			await tap(button, 2)
			await frames(int(opts.get("pace", 10)))
			t += 16
	steer(Vector2.ZERO)
	auto_dialogue = true
	took["%s %s" % [id, button if button != "" else "nobody"]] = t / 60
	print("NOTE state ", c.state, " flag ", GameState.has_flag("nc_odd_" + id), " known ", c.known("nc_odd_" + id), " t ", t)
	print("NOTE %s with %s: %d s" % [id, button if button != "" else "nothing", t / 60])
	return c.state == "over"

## Where the next thing to do is: an offer that lies at a place.
func _next_offer() -> Vector2:
	var best := Vector2.INF
	for o in room().offers:
		if o.reach.x > 1000.0:
			continue
		var at: Vector2 = o.at.position if o.at is Node2D else o.at
		if best == Vector2.INF or absf(at.x - nico().position.x) < absf(best.x - nico().position.x):
			best = at
	var o := _one()
	if best == Vector2.INF and o != null and (o.get("_walks") == true or o.get("_arm") == true):
		return nico().position + Vector2(-60.0 if o.get("_walks") == true else 60.0, 0)
	return best

func _home(what: String) -> void:
	await press_sheet("stay")
	check(await until(func(): return After.job == null and not w.transitioning, 900), what + ": he stays")
	await frames(70)
	tidy(what)

## An evening on which the telephone has rung before. Until then there are no odd calls and none of their marks, and in Tess's shop it
## would ring first.
func _night(id: String, spawn: String, opts: Dictionary = {}) -> void:
	var o := opts.duplicate()
	o["flags"] = opts.get("flags", []) + ["calls_told"]
	await evening(id, spawn, o)

## A call from beginning to end, three ways in one evening of the game.
func _play(id: String, at: String, buttons: Array, opts: Dictionary = {}) -> void:
	var c: Node = After.parts.calls
	for b in buttons:
		await _night(at, "x:300", opts)
		var cash: int = GameState.xp + GameState.level * 100000
		check(await _solo(id, b, opts), "%s: done with %s" % [id, b if b != "" else "nothing at all"])
		check(GameState.has_flag("nc_odd_" + id), "%s: it is written down" % id)
		check(await until(func(): return w.top_menu() is ResultSheet, 900), "%s: the sheet" % id)
		check(c.known("nc_odd_" + id)[1] == 1, "%s: one bell, no more" % id)
		check(GameState.xp + GameState.level * 100000 > cash, "%s: paid" % id)
		if b == buttons[-1]:
			await frames(100)
			await snap(id + "_sheet")
		await _home("%s with %s" % [id, b])

func _cat() -> void:
	shots = [[2, "cat_1"]]
	await _play("cat", "int_records", ["interact", "punch"])
func _cat2() -> void:
	shots = [[27, "cat_2"], [41, "cat_3"]]
	await _play("cat", "int_records", ["", "kick"])
func _fourteen() -> void:
	shots = [[8, "fourteen_1"], [22, "fourteen_2"]]
	await _play("fourteen", "oq_kettle", ["interact", "punch"])
func _fourteen2() -> void:
	await _play("fourteen", "oq_kettle", ["kick", ""])
func _window() -> void:
	shots = [[2, "window_1"], [4, "window_2"]]
	await _play("window", "oq_kettle", ["interact", "punch"])
func _window2() -> void:
	await _play("window", "oq_kettle", ["kick", ""])
func _reception() -> void:
	shots = [[4, "reception_1"], [16, "reception_2"]]
	await _play("reception", "oq_kettle", ["interact", "punch"])
func _reception2() -> void:
	await _play("reception", "oq_kettle", ["kick", ""])
func _ida() -> void:
	shots = [[7, "ida_1"], [15, "ida_2"]]
	await _play("ida", "oq_kettle", ["interact", "punch"])
func _ida2() -> void:
	answer = 1                           # impolite: she says RUN, and he is asked again
	await _night("oq_kettle", "x:300")
	var k: CallKind = await ring("nc_odd_ida")
	k.it.fed = 3
	var seen := [0]
	for i in 900:
		await frames(4)
		if k.it != null and is_instance_valid(k) and k.it.run_from_her > 0:
			seen[0] += 1
			answer = 0
			break
		if room().offers.size() > 0:
			await tap("interact")
			nico().position.x += 6.0
	check(seen[0] == 1, "ida2: FURNACE was the wrong word")
	After.parts.calls.give_up()
	await until(func(): return After.job == null and not w.transitioning, 600)
	answer = 0
	await _play("ida", "oq_kettle", ["kick", ""])
func _stars() -> void:
	shots = [[3, "stars_1"], [22, "stars_2"], [41, "stars_3"], [47, "stars_4"], [57, "stars_5"]]
	await _play("stars", "oq_kettle", ["interact"])
func _stars2() -> void:
	await _play("stars", "oq_kettle", ["punch", "kick"])
func _nothing() -> void:
	shots = [[4, "nothing_1"], [15, "nothing_2"], [24, "nothing_3"]]
	await _play("nothing", "oq_kettle", ["interact", "punch"])
func _nothing2() -> void:
	await _play("nothing", "oq_kettle", ["kick", ""])
func _toll() -> void:
	shots = [[5, "toll_1"], [9, "toll_2"]]
	await _play("toll", "oq_kettle", ["interact", "punch"], {"pace": 24})
func _toll2() -> void:
	await _play("toll", "oq_kettle", ["kick", ""], {"pace": 24})
func _dog() -> void:
	shots = [[5, "dog_1"], [16, "dog_2"], [28, "dog_3"]]
	await _play("dog", "oq_kettle", ["interact", "punch"])
func _dog2() -> void:
	await _play("dog", "oq_kettle", ["kick", ""])
func _glove() -> void:
	shots = [[2, "glove_1"], [6, "glove_2"], [30, "glove_3"]]
	await _play("glove", "oq_kettle", ["interact", "punch"])
func _glove2() -> void:
	await _play("glove", "oq_kettle", ["kick", ""])
func _harold() -> void:
	shots = [[4, "harold_1"], [8, "harold_2"]]
	await _play("harold", "oq_kettle", ["interact", "punch"])
func _harold2() -> void:
	await _play("harold", "oq_kettle", ["kick", ""])
func _hopscotch() -> void:
	shots = [[6, "hopscotch_1"], [16, "hopscotch_2"], [25, "hopscotch_3"]]
	await _play("hopscotch", "oq_kettle", ["interact", "punch"])
func _hopscotch2() -> void:
	await _play("hopscotch", "oq_kettle", ["kick", ""])

## He walks out of the street: no pay, no loss, and it lies there again.
func _left() -> void:
	await _night("oq_kettle", "x:900")
	var c: Node = After.parts.calls
	var cash: int = GameState.cash
	check(await ring("nc_odd_reception") != null, "left: it begins")
	await until(func(): return not w.dialogue.active and nico().control_enabled, 900)
	nico().position.x = 14.0
	steer(Vector2(-1, 0))
	check(await until(func(): return After.job == null and not w.transitioning, 600), "left: he has gone")
	steer(Vector2.ZERO)
	await frames(60)
	check(GameState.cash == cash and not GameState.has_flag("nc_odd_reception") and str(c.book().get("out", "")) == "nc_odd_reception", "left: nothing paid, nothing lost, it waits")
	check(room().room_id == "cm_canalwalk" and not GameState.night, "left: he stands there by day")
	tidy("left")
	# by the stairs of the roof, and hanging up in the middle of a box, of a lap, of the stars
	for row in [["cat", 60], ["window", 200], ["stars", 60], ["glove", 260], ["hopscotch", 90], ["dog", 300]]:
		check(await ring("nc_odd_" + row[0]) != null, "left: %s begins" % row[0])
		await frames(row[1])
		c.give_up()
		check(await until(func(): return After.job == null and not w.transitioning and not w.dialogue.active, 900), "left: %s is hung up" % row[0])
		await frames(60)
		tidy("left " + row[0])
	# knocked out: it does not happen, but if it did
	god = false
	await ring("nc_odd_toll")
	floor_him()
	check(await until(func(): return w.top_menu() is ResultSheet, 900), "left: the line went dead")
	god = true
	await _home("left toll")

## A second time, with the mark of the first in the street, at heat 10, in the quick way of somebody who knows it.
func _again() -> void:
	for row in [["dog", "fr_dockgate"], ["reception", "cm_canalwalk"], ["hopscotch", "up_velvet"]]:
		await _night(row[1], "x:300", {"after": {"calls": {"best": {"nc_odd_" + row[0]: [1, 1]}}}})
		GameState.set_flag("nc_odd_" + row[0])
		var c: Node = After.parts.calls
		check(not c._air(c.find("nc_odd_" + row[0])).is_empty() and c._air(c.find("nc_odd_" + row[0])) == c.find("nc_odd_" + row[0]).again, "again: %s rings with other words" % row[0])
		check(await _solo(row[0], "interact", {"heat": 10}), "again: %s" % row[0])
		await _home("again " + row[0])

## What stays, by day.
func _marks() -> void:
	await _by_day(["int_records", "oq_chainlot", "cm_canalwalk", "iy_foundry", "nm_rooftops"])
func _marks2() -> void:
	await _by_day(["ul_tunnel", "fr_dockgate", "bw_steps", "bw_midway", "up_velvet"])
	check(nico().held == "umbrella", "marks: the umbrella may be taken")

func _by_day(rooms: Array) -> void:
	var day := {"int_records": ["cat", 420, "odd_cat"], "oq_chainlot": ["fourteen", 700, "odd_door"], "cm_canalwalk": ["reception", 740, ""], "iy_foundry": ["ida", 660, "odd_ida"],
		"nm_rooftops": ["stars", 1340, "odd_stars"], "ul_tunnel": ["toll", 470, ""], "fr_dockgate": ["dog", 460, ""], "bw_steps": ["glove", 480, ""],
		"bw_midway": ["harold", 940, ""], "up_velvet": ["hopscotch", 700, "odd_umbrella"]}
	for id in rooms:
		var d: Array = day[id]
		await _night(id, "x:%d" % d[1], {"after": {"calls": {"shows": 4, "gloves": 1}}})
		var before := room().world_node.get_child_count() + room().bg_root.get_child_count()
		GameState.set_flag("nc_odd_" + d[0])
		await w.change_room(id, "x:%d" % d[1])
		await frames(40)
		check(room().world_node.get_child_count() + room().bg_root.get_child_count() > before, "marks: %s has something of it" % id)
		check(room().things.is_empty(), "marks: %s: nothing that goes with a job" % id)
		await snap("mark_" + str(d[0]))
		if d[0] == "stars":
			check(await ask("odd_stars", 0), "marks: the stars answer")
			await frames(170)
			await snap("mark_stars_2")
			check(room().find_children("*", "CanvasLayer", true, false).any(func(l): return l is OddThings.StarSky), "marks: stars over the roofs")
			await frames(520)
			check(not After.parts.odds._sky, "marks: and lights again")
			await frames(100)
			check(await ask("odd_stars", 0), "marks: once more")
			await frames(60)
			check(After.parts.odds._sky and await ask("odd_stars", 0), "marks: the lever answers while the stars are out")
			await frames(30)
			check(not After.parts.odds._sky, "marks: and turns the lights on again")
			dummy(nico().position.x + 220.0, nico().position.y)
			await tap("interact", 3)
			await frames(10)
			check(not After.parts.odds._sky and w.hud.toast_box.get_children().any(func(c): return "Then the stars." in str(c.get_meta("said", ["?"])[0])), "marks: in a fight he is told why not")
			kill_all()
		elif d[2] != "":
			await use(d[2])
			await frames(100)

## Harold's one free card a show.
func _marks3() -> void:
	await _night("bw_midway", "x:930", {"after": {"calls": {"shows": 2}}})
	GameState.set_flag("nc_odd_harold")
	await w.change_room("bw_midway", "x:930")
	for i in 2:
		check(await ask(str(room().props.filter(func(p): return p.type == "harold").map(func(p): return GameState.pick(p.talk, ""))[0]), 0), "marks: Harold answers")
		await frames(110)
		if i == 0:
			await snap("mark_harold_2")
			await frames(500)
		check(int(After.parts.calls.book().get("harold", 0)) == 3, "marks: one card a show about a dark lamp")

## What stays by night: a head in a window, two who dance, an officer who leans.
func _nights() -> void:
	for d in [["oq_kettle", "window", 1300], ["cm_canalwalk", "reception", 700], ["nm_marquee", "nothing", 330]]:
		await _night(d[0], "x:%d" % d[2])
		GameState.set_flag("nc_odd_" + d[1])
		GameState.set_flag("nc_odd_window_two")
		GameState.night = true
		await w.change_room(d[0], "x:%d" % d[2])
		Night.fall(room())
		await frames(70)
		check(room().find_npc({"window": "nobody", "reception": "odd_pair", "nothing": "price"}[d[1]]) != null or d[1] == "window", "nights: " + d[1])
		await snap("night_" + d[1])

## Rows and files fit each other.
func _small() -> void:
	await _night("oq_kettle", "x:300")
	var c: Node = After.parts.calls
	for o in c.own().odd:
		check(c.script_of(c.find(o.id)) != "" and ResourceLoader.exists("res://scripts/after/odd_%s.gd" % str(o.id).trim_prefix("nc_odd_")), "small: %s has a script" % o.id)
	check(c.own().odd.filter(func(o): return o.get("once", false)).map(func(o): return o.id) == ["nc_odd_fourteen", "nc_odd_glove", "nc_odd_harold"], "small: three of them come once")
	check(GameState.check("nc_odd_cat") == false and not Content.items.nc_key_fourteen.is_empty(), "small: the key")

## Somebody who cannot leave the stick alone holds the radio up all the same: the third time they dance to the end.
func _restless() -> void:
	await _night("oq_kettle", "x:300")
	var c: Node = After.parts.calls
	var k: CallKind = await ring("nc_odd_reception")
	var t := 0
	while t < 7200 and c.state == "call":
		steer(Vector2.ZERO if w.dialogue.active else [Vector2(1, 0), Vector2(-1, 0), Vector2.ZERO][(t / 24) % 3])
		await frames(12)
		t += 12
	steer(Vector2.ZERO)
	check(c.state == "over", "restless: over within two minutes (%d s, held up %d times)" % [t / 60, k.it._tries if is_instance_valid(k) else 0])
	await _home("restless")
