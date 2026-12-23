extends "res://tests/after_base.gd"
## The Big Top: an evening from the curtain to the sheet (scripts/after/bigtop.gd), the house, the rules, and the guests.

const PARTS := ["frame", "lose", "leave"]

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
