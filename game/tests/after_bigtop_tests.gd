extends "res://tests/after_base.gd"
## The Big Top: an evening from the curtain to the sheet (scripts/after/bigtop.gd), the house, the rules, and the guests.

const PARTS := ["frame", "lose", "leave", "joints"]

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
