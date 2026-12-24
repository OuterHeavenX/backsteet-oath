extends "res://tests/after_base.gd"
## The Big Top: an evening from the curtain to the sheet (scripts/after/bigtop.gd), the house, the rules, and the guests.

const PARTS := ["frame", "lose", "leave", "joints", "both_down", "paid_once", "last_word", "star_kept", "shout", "still_talks", "owed", "owed_ring", "any_moment"]

func _frame() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = await curtain_up(1)
	var over := [null]
	t.ended.connect(func(won): over[0] = won)
	check(After.job == t and room().arena != Vector2.ZERO and room().exits_locked, "frame: he is in the ring, and it is closed")
	check(t.show != null and t.show.points >= 10.0, "frame: the house keeps its books")
	check(await brawl("punch", func(): return t.bout == 1, 9000), "frame: PUNCH alone wins the first bout")
	check(await brawl("kick", func(): return t.state == "guest", 9000), "frame: KICK alone wins the second")
	await frames(30)
	check(t.guests.size() == 1 and t.guests[0].b.boss_id == "duke" and t.guests[0].b.hat == "chef", "frame: Duke comes in with his hat")
	check(w.hud.boss_shown() if w.hud.has_method("boss_shown") else true, "frame: his bar stands there")
	check(await brawl("punch", func(): return t.state == "over", 14000), "frame: PUNCH alone wins the main event")
	check(t.guests.is_empty() or t.guests[0].tricks >= 3, "frame: not before his trick was seen three times")
	await press_sheet("stay")
	check(over[0] == true, "frame: it was won")
	await frames(60)
	tidy("frame")

func _lose() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = await curtain_up(3, 2)
	t.show.count("bull", 2)
	for i in 2:
		floor_him()
		check(await until(func(): return w.top_menu() is ResultSheet, 900), "lose: NOT TONIGHT, not the usual menu")
		await press_sheet("go")
		check(await until(func(): return t.state == "guest", 300), "lose: AGAIN is quick, and it is the guest again")
		await frames(10)
		check(nico().hp == GameState.max_hp() and t.guests.size() == 1 and t.guests[0].b.boss_id == "otto", "lose: he is fresh, Otto as well")
		check(t.show.stars.get("bull", 0) == 0, "lose: this try's stars do not count for the next")
	floor_him()
	await press_sheet("stay")
	await frames(60)
	check(After.job == null and nico().hp > 0, "lose: CALL IT A NIGHT")
	tidy("lose")

func _leave() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = await curtain_up(5)
	t.give_up()
	await frames(60)
	check(After.job == null, "leave: he leaves the ring")
	tidy("leave")

## What the pieces of the tent share: over the curb and back, the words of the sign, the hints that come once.
func _joints() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = await curtain_up(3)
	var hp := nico().hp
	for x in [410.0, 520.0, 790.0]:      # Walter, the drums, Tess at the back
		nico().position = Vector2(x, 224)
		await frames(2)
		check(not nico().current_context_text().contains(str({410.0: "Walter", 520.0: "Drums", 790.0: "Tess"}[x])), "joints: nobody looks at things in the middle of a bout (%s)" % nico().current_context_text())
	for side in [-1, 1]:
		var back := [null]
		(func(): back[0] = await t.over_the_curb(nico(), side, 60)).call()
		await frames(50)
		check(signf(nico().position.x - 640.0) == side and absf(nico().position.x - 640.0) > 296.0, "joints: he lies in the tiers (%d)" % nico().position.x)
		check(not nico().is_hittable() and nico().z > 5.0, "joints: nobody reaches him there")
		check(await until(func(): return back[0] != null, 120), "joints: and he comes back")
		check(back[0] == true and absf(nico().position.x - 640.0) < 296.0 and nico().z == 0.0 and nico().hp == hp, "joints: into the ring, unhurt")
		await frames(20)
		steer(Vector2(-side, 0))
		var x := nico().position.x
		await frames(20)
		check(absf(nico().position.x - x) > 10.0, "joints: and he can walk again")
		steer(Vector2.ZERO)
	var gone := [null]
	(func(): gone[0] = await t.over_the_curb(nico(), 1, 200)).call()
	await frames(60)
	t.give_up()
	await until(func(): return gone[0] != null, 60)
	check(gone[0] == false and not nico().frozen, "joints: the evening ends while he lies out there, and he is not stuck")
	await frames(30)
	check(BtShow.word("punch_c") == "COMBO" and BtShow.word("swing_long") == "PROP" and BtShow.word("thrown") == "THROW" and BtShow.word("punch_a") == "", "joints: the words of the sign")
	t.hint_once("bt_hint_3")
	check(GameState.after.bigtop.seen.has("bt_hint_3"), "joints: a hint is given once")
	tidy("joints")

## He goes down in the same moment as the guest: the evening is won all the same, and he gets up for it.
func _both_down() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	for no in [1, 2]:
		var t: Node = await curtain_up(no, 2)
		var over := [null]
		t.ended.connect(func(won): over[0] = won, CONNECT_ONE_SHOT)
		floor_him()
		for g in t.guests:
			g.tricks = 9
			g.b.hp = 1
			g.tap_out()
		check(await until(func(): return w.top_menu() is ResultSheet, 1500), "both down %d: there is a sheet" % no)
		var d: Dictionary = w.top_menu().data
		check(d.title == str(t.own().sheet.won) and not d.lost and d.marks[0][1], "both down %d: whoever has won is told so (%s)" % [no, d.title])
		await press_sheet("stay")
		await frames(60)
		check(over[0] == true and nico().hp > 0 and not w.defeated, "both down %d: he stands, and it was won" % no)
		god = true
		tidy("both down %d" % no)

## What NOT TONIGHT has paid is not paid again to whoever closes the game on the sheet and goes on.
func _paid_once() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = await curtain_up(1, 0)
	t._note_run({"from": 1, "stars": {}, "given": 0.0, "blows": 0, "alone": false})
	t.bout = 1
	floor_him()
	await until(func(): return w.top_menu() is ResultSheet, 900)
	check(int(w.top_menu().data.xp[0]) > 0, "paid once: half of the first bout")
	check(float(t.left_open().get("given", 0.0)) > 0.02, "paid once: and the open evening knows it (%s)" % t.left_open().get("given"))
	await press_sheet("stay")
	await frames(60)
	tidy("paid once")
	# another evening is still open, which has paid its share: what this one pays is not written over it
	GameState.after.bigtop["run"] = {"no": 3, "from": 2, "given": 0.07, "tries": 0, "hp": 50, "points": 20}
	t = await curtain_up(1, 0)
	floor_him()
	await until(func(): return w.top_menu() is ResultSheet, 900)
	check(int(t.left_open().get("no", 0)) == 3 and float(t.left_open().given) > 0.06, "paid once: the other evening keeps what it has paid (%s)" % t.left_open().get("given"))
	await press_sheet("stay")
	await frames(60)
	tidy("paid once, another")

## Tess shouts something across the ring before the first bout and walks over. Her light goes when she goes.
func _shout() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	GameState.after["bigtop"] = {"met": {"1": 2}}
	GameState.after["story"] = {"list": 1, "drum": 7, "home": 1, "stand": 1}
	var t: Node = After.parts.bigtop
	t.raise(1)
	check(await until(func(): return room().find_npc("tess") != null, 3000), "shout: she comes over")
	check(await until(func(): return t.state == "bout", 6000), "shout: and then the first bout")
	await frames(30)
	check(room().find_npc("tess") == null, "shout: she is back at her desk")
	check(t._spots.all(func(s): return is_instance_valid(s) and is_instance_valid(s.who)), "shout: no light without somebody in it (%d)" % t._spots.size())
	await snap("shout")
	t.give_up()
	await frames(60)
	tidy("shout")

## The evening is won, and something goes on between the people here: there is nothing left to give up, the sheet comes after it.
func _still_talks() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	GameState.after["story"] = {"list": 1, "drum": 2}
	GameState.after["bigtop"] = {"met": {"3": 2}, "done": [1, 2, 3], "stars": {"1": [1, 0, 0], "2": [1, 0, 0], "3": [1, 0, 0]}}
	var t: Node = await curtain_up(3, 2)
	check(t.quit_word() != "", "still talks: in the fight he can call it a night")
	for l in Content.after.lamps.lamps:
		GameState.after.lamps[l.id] = 1
	t.guests[0].tricks = 9
	t.guests[0].b.hp = 1
	t.guests[0].tap_out()
	check(await until(func(): return w.hud.timer_label.text != "", 6000), "still talks: he has not told her yet")
	check(w.can_open_menu() and t.quit_word() == "", "still talks: there is nothing to give up any more")
	nico().position = room().find_npc("tess").position + Vector2(-30, 4)
	check(await until(func(): return w.top_menu() is ResultSheet, 6000), "still talks: then the sheet")
	await press_sheet("stay")
	await frames(60)
	tidy("still talks")

## The open ring as well: from the bow to the sheet it stands in the book, and the sheet pays it once.
func _owed_ring() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	GameState.after["bigtop"] = {"open_met": 1}
	var t: Node = After.parts.bigtop
	t.open_ring(1)
	check(await until(func(): return t.state == "bout", 2400), "owed ring: round 1")
	t.ring.rest.cash = 100
	var had := GameState.cash
	t.ring.over("bow", t.run)
	await frames(3)
	check(int(t.book().get("owed", {}).get("cash", 0)) == 100, "owed ring: it stands in the book")
	check(await until(func(): return w.top_menu() is ResultSheet, 2400), "owed ring: the sheet")
	check(GameState.cash == had + 100 and not t.book().has("owed"), "owed ring: paid once ($%d)" % (GameState.cash - had))
	await press_sheet("stay")
	await frames(60)
	tidy("owed ring")

## Won, and the game is closed before the sheet: what the evening brought is his when he comes back, once.
func _owed() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	GameState.after["bigtop"] = {"met": {"1": 2}}
	var t: Node = await curtain_up(1, 0)
	t.raise(1, 2)
	await until(func(): return t.state == "guest", 1800)
	var had := [GameState.cash, Pay.have()]
	t.guests[0].tricks = 9
	t.guests[0].b.hp = 1
	t.guests[0].tap_out()
	check(await until(func(): return t.won(1), 600), "owed: it is won")
	check(GameState.after.bigtop.has("owed"), "owed: the save knows what he has not been given yet")
	t._gave = 1                          # he left between the third star and the sheet
	After.drop()
	check(t._gave == 0, "owed: in another game nobody says on the sheet that he gave him a hat")
	w._load_room("bw_under", "door:bigtop")
	await frames(30)
	check(GameState.cash > int(had[0]) and Pay.have() >= int(had[1]) + 6, "owed: he has it ($%d, %d tickets)" % [GameState.cash - int(had[0]), Pay.have() - int(had[1])])
	had = [GameState.cash, Pay.have()]
	w._load_room("bw_under", "door:bigtop")
	await frames(30)
	check(GameState.cash == int(had[0]) and Pay.have() == int(had[1]) and not GameState.after.bigtop.has("owed"), "owed: once")
	t = await curtain_up(1, 2)
	t.guests[0].tricks = 9
	t.guests[0].b.hp = 1
	t.guests[0].tap_out()
	check(await until(func(): return w.top_menu() is ResultSheet, 2400), "owed: whoever stays gets it from the sheet")
	check(not GameState.after.bigtop.has("owed"), "owed: and nothing is left over")
	await press_sheet("stay")
	await frames(60)
	tidy("owed")

## Tess has one sentence for whoever goes down, not two.
func _last_word() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = await curtain_up(1, 0)
	var heard := {}
	room().call_from(Vector2(790, 150), "")
	await frames(3)
	t.show.gap = 9999                # whatever she says from now on is about him lying there
	floor_him()
	for i in 200:
		await get_tree().physics_frame
		if w.top_menu() != null:
			break
		for b in room().bubbles:
			if is_instance_valid(b) and b.spot.distance_to(Vector2(790, 150)) < 2.0:
				heard[b.get_instance_id()] = true
	check(heard.size() == 1, "last word: one sentence from the desk (%d)" % heard.size())
	await press_sheet("stay")
	await frames(60)
	tidy("last word")

## A star in the middle of a fight is saved like everything else in the ring: whoever closes the game now stands before the tent, healthy.
func _star_kept() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = await curtain_up(1, 0)
	god = false
	nico().hp = 9
	await frames(2)
	t.show.count("pancake", 3)
	var saved: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SaveService.slot_path(SaveService.current_slot)))
	var text := JSON.stringify(saved)
	check(text.contains("\"room\":\"bw_under\"") and not text.contains("\"hp\":9.0") and not text.contains("\"hp\":9,"), "star kept: saved before the tent, and healthy (%s)" % text.substr(maxi(0, text.find("\"hp\":")), 12))
	god = true
	t.give_up()
	await frames(80)
	tidy("star kept")

## CALL IT A NIGHT, or a fall, at any moment of any evening: nothing of the tent hangs on him, in the light or on the screen.
func _any_moment() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(OS.get_environment("SEED")) if OS.get_environment("SEED") != "" else 7
	await evening("bw_bigtop", "x:900", {"level": 24, "lamps": 28})
	await frames(30)
	var t: Node = After.parts.bigtop
	var npcs := _who()
	var tries := int(OS.get_environment("TRIES")) if OS.get_environment("TRIES") != "" else 9
	for k in tries:
		var no := rng.randi_range(1, 9)
		var from := rng.randi_range(0, 2)
		var fall := rng.randf() < 0.35
		var again := rng.randf() < 0.5
		var at := rng.randi_range(1, 1500)
		var what := "any moment %d (evening %d, from %d, tick %d%s%s)" % [k, no, from, at, ", falls" if fall else "", ", again" if again else ""]
		if no == 9:
			t.open_ring([1, 5, 15, 20, 25, 30, 35][rng.randi_range(0, 6)])
		else:
			t.raise(no, from, from == 2 and rng.randf() < 0.5)
		if from == 2 or no == 9:
			for i in rng.randi_range(0, 700):
				await get_tree().physics_frame
				if t.state == "guest":
					break
			for g in t.guests:
				if is_instance_valid(g.b) and rng.randf() < 0.7:
					g.clock = mini(g.clock, 20)
		await brawl(["punch", "kick"][k % 2], func(): return w.top_menu() != null, at)
		var where := "%s bout %d" % [t.state, t.bout]
		if fall and w.top_menu() == null and t.fighting():
			floor_him()
			await until(func(): return w.top_menu() is ResultSheet or (t.company != null and t.company.lifting), 900)
			god = true
			if again and w.top_menu() is ResultSheet:
				await press_sheet("go")
				await frames(rng.randi_range(1, 400))
		if w.top_menu() is ResultSheet:
			await press_sheet("stay")
		else:
			for i in 1500:
				if w.can_open_menu() or w.top_menu() != null:
					break
				await frames(1)
			if w.top_menu() is ResultSheet:
				await press_sheet("stay")
			elif After.job != null:
				where += " -> %s" % t.state
				t.give_up()
		await until(func(): return After.job == null, 200)
		await frames(130)
		what += " " + where
		tidy(what)
		var p := nico()
		var r := room()
		check(not p.frozen and not p.has_meta("scripted_freeze") and p.scripted_anim == "" and p.visible and p.z == 0.0 and p.lean == 0.0 and p.state in ["idle", "walk"], what + ": he stands like anybody (%s, '%s', z %.1f, lean %.3f, frozen %s, visible %s)" % [p.state, p.scripted_anim, p.z, p.lean, [p.frozen, p.has_meta("scripted_freeze")], p.visible])
		check(is_equal_approx(r.vis._dark_target, 1.0) and r.work_lights.is_empty(), what + ": the lights are up (%.2f)" % r.vis._dark_target)
		check(not w.hud.trick_sign.visible and not r.boss_active and not r.cutscene and r.projectiles.is_empty(), what + ": no sign, no bar, no scene")
		check(_who() == npcs, what + ": everybody is in his place (%s)" % [_who()])
		check(enemies().is_empty() and t.show == null and t.company == null and t.ring == null and t.rules.is_empty(), what + ": the ring is empty")
		check(not Story.errand_calls.has("snuff") and r.bubbles.filter(func(b): return is_instance_valid(b)).is_empty(), what + ": nobody goes on talking")
		for who in ["tess", "benny", "walter"]:
			for x in r.vis.life.reels:
				if x.name == "an_" + who and is_instance_valid(x.spr):
					check(x.spr.visible, what + ": %s is painted again" % who)
		var home := p.position.x
		steer(Vector2(-1, 0))
		await frames(20)
		steer(Vector2.ZERO)
		check(absf(p.position.x - home) > 8.0, what + ": he can walk")

func _who() -> Array:
	var out: Array = []
	for a in room().actors:
		if a is NPC:
			out.append(a.npc_id)
	out.sort()
	return out
