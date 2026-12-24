extends "res://tests/after_base.gd"
## The hat tree: buying, wearing, taking off, on whose head and when; and that each useful thing does what its card says.

const PARTS := ["table", "counter", "turns", "heads", "manners", "useful", "songs", "told"]

func _prizes() -> Node:
	return After.prizes

func _table() -> void:
	await evening("bw_midway", "x:812", {"lamps": 28})
	var cost := 0
	for id in _prizes().table():
		var p: Dictionary = _prizes().prize(id)
		cost += int(p.get("cost", 0))
		check(p.has("cost") != p.has("of"), "table: %s is bought or won, never both" % id)
		check(str(p.name).length() <= 26 and (p.has("of") or str(p.says).length() <= 48), "table: the words of %s fit on their card" % id)
		if p.tab == "hats":
			check(SpriteLib.hat(id).get("texture") != null, "table: there is a picture of the hat %s" % id)
		if p.has("track"):
			check(Audio.has_music(p.track), "table: %s can be played" % id)
		if p.has("icon"):
			check(SpriteLib.icon(p.icon) != null, "table: %s has its icon" % id)
	check(cost > 500 and cost < 800, "table: everything together costs %d tickets" % cost)
	_won_ways()

func _counter() -> void:
	await evening("bw_midway", "x:812", {"lamps": 28})
	GameState.after["purse"] = {"tickets": 30, "ever": 30}
	GameState.set_flag("ah_prizes")
	var m := PrizeMenu.new()
	w.push_menu(m)
	await frames(20)
	m._press("cone")
	check(m.chosen == "cone" and Pay.have() == 30 and not GameState.has_prize("cone"), "counter: a touch only shows it")
	m._go()
	m._go()
	check(GameState.has_prize("cone") and Pay.have() == 16 and GameState.worn("nico") == "cone", "counter: bought, and he has it on, also when the thumb taps twice")
	m._press("tophat")
	check(m.go.disabled, "counter: the top hat is too dear")
	m._go()
	check(not GameState.has_prize("tophat") and Pay.have() == 16, "counter: and stays where it is")
	m._press("cone")
	m._go()
	check(GameState.worn("nico") == "", "counter: off")
	m._go()
	check(GameState.worn("nico") == "cone", "counter: on again, for nothing")
	check(not m.dog.visible, "counter: no button for Biscuit without the string")
	m._tab("useful")
	await frames(4)
	m._press("string")
	m._go()
	check(GameState.has_prize("string") and Pay.have() == 1, "counter: the string")
	m._tab("hats")
	await frames(4)
	m._press("cone")
	check(m.dog.visible, "counter: now the dog can too")
	m._go_dog()
	check(GameState.worn("biscuit") == "cone" and GameState.worn("nico") == "", "counter: there is one cone")
	check(m.mirror.dog and m.mirror.dog_hat == "cone" and m.mirror.hat == "", "counter: and the mirror shows it on the dog (%s, %s)" % [m.mirror.hat, m.mirror.dog_hat])
	var kept: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SaveService.slot_path(SaveService.current_slot)))
	check(kept.data.after.wear.get("biscuit", "") == "cone", "counter: who wears what is saved at once")
	await screen(m, "counter")
	m.close()
	await frames(10)
	GameState.from_dict(JSON.parse_string(JSON.stringify(GameState.to_dict())))
	check(GameState.has_prize("cone") and GameState.worn("biscuit") == "cone" and Pay.have() == 1, "counter: the save knows it all")
	# somebody who has everything sees every page, and what he may only win says so
	for id in _prizes().table():
		_prizes().give(id)
	var all := PrizeMenu.wear_only()
	w.push_menu(all)
	await frames(20)
	for t in ["hats", "records", "useful"]:
		all._tab(t)
		await frames(4)
		check(all.ids().size() == _prizes().of_tab(t).size(), "counter: all of %s in the wardrobe" % t)
	all.close()
	await frames(10)

## Every prize has a way to it: it is bought, or something in the game gives it to him, and that is written in the data of whoever does.
func _won_ways() -> void:
	var from := {}
	for row in After.parts.bigtop.own().evenings:
		from[str(row.hat)] = str(row.id)
	for row in After.parts.calls.own().get("hats", []):
		from[str(load("res://scripts/after/call_hat.gd").SHELF.get(str(row.id).trim_prefix("nc_hat_"), ""))] = str(row.id)
	check(from.size() == 16, "table: eight guests and eight men in hats, and every hat is another one (%s)" % [from])
	for id in _prizes().table():
		if not _prizes().prize(id).has("cost"):
			check(from.has(id) or id in ["pass", "inspector"], "table: somebody gives him %s" % id)

## One more turn of the brass key, as often as there are dark lamps it fits: nobody who goes on playing stands before a lamp for good.
func _turns() -> void:
	await evening("bw_midway", "x:812", {"lamps": 60})
	GameState.after["purse"] = {"tickets": 100, "ever": 100}
	GameState.set_flag("ah_prizes")
	check(not "turn" in _prizes().of_tab("useful") and not _prizes().buy("turn"), "turns: not before he has the key")
	After.lamps.give_key()
	var had: int = After.lamps.turns_left()
	check(had == 12 and "turn" in _prizes().of_tab("useful"), "turns: then it lies on the counter (%d)" % had)
	var m := PrizeMenu.new()
	w.push_menu(m)
	await frames(20)
	for i in 2:                                 # with the keyboard: R turns the page
		await letter_key(KEY_R)
		await frames(4)
	check(m.tab == "useful", "turns: R leads to the useful things (%s)" % m.tab)
	m._press("turn")
	check("12" in m.words.text and not m.go.disabled, "turns: the card counts them (%s)" % m.words.text)
	await screen(m, "turns, the card")
	await snap("turn")
	m._go()
	check(After.lamps.turns_left() == 13 and Pay.have() == 60 and not GameState.has_prize("turn") and "13" in m.words.text, "turns: one more, and it stays on the counter (%d, %s)" % [After.lamps.turns_left(), m.words.text])
	m._go()
	check(After.lamps.turns_left() == 13 and Pay.have() == 60, "turns: a thumb that taps twice buys one")
	for i in 24:
		await get_tree().process_frame
	m._go()
	check(After.lamps.turns_left() == 14 and Pay.have() == 20, "turns: and one more")
	for i in 24:
		await get_tree().process_frame
	m._press("turn")
	check(m.go.disabled, "turns: then the tickets are gone")
	m._go()
	check(After.lamps.turns_left() == 14 and Pay.have() == 20, "turns: nothing for nothing")
	m.close()
	await frames(10)
	var dark: Array = After.lamps.list().filter(func(l): return After.lamps.fits(l) and not After.lamps.burns(l.id))
	check(After.lamps.dark_for_key() == dark.size(), "turns: how many lamps it still fits (%d)" % dark.size())
	for l in dark:
		if After.lamps.turns_left() > 0 and dark.find(l) < dark.size() - 1:
			After.lamps.turn(l.id)
			await frames(2)
			After.lamps.more_turns()
	GameState.after.purse.tickets = 100
	check(After.lamps.dark_for_key() == 1 and not "turn" in _prizes().of_tab("useful") and not _prizes().buy("turn") and Pay.have() == 100, "turns: nobody sells him one that fits nothing (%d dark)" % After.lamps.dark_for_key())
	tidy("turns")

## Wherever his head goes, the hat goes: for every frame of every movement of Nico and of the dog.
func _heads() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 28})
	for id in ["nico", "nico_hat", "biscuit"]:
		var s: Dictionary = SpriteLib.character(id)
		if s.is_empty():
			check(false, "heads: no sheet %s" % id)
			continue
		var heads: Array = s.head
		check(heads.size() == s.rects.size(), "heads: %s has a head in each of its %d frames (%d)" % [id, s.rects.size(), heads.size()])
	var hats: Array = _prizes().of_tab("hats")
	for id in hats:
		var h: Dictionary = SpriteLib.hat(id)
		var t: Texture2D = h.texture
		var at: Vector2 = h.at
		check(at.x < 0.0 and -at.x < t.get_width() and at.y < 0.0 and -at.y < t.get_height() * 1.6, "heads: %s sits on the head and not beside it (%s of %s)" % [id, at, t.get_size()])
	_prizes().give("tophat")
	_prizes().wear("nico", "tophat")
	await frames(4)
	check(nico().hat == "tophat", "heads: he has it on in the street")
	for a in ["walk", "run", "jump", "punch1", "kick1", "guard", "knockdown", "getup", "climb"]:
		if nico().sheet.anims.has(a):
			nico().play_anim(a)
			await frames(3)
	check(nico().hat == "tophat", "heads: and through every movement")

## Hats are for the street. In a scene of the story, on the date and with the uniform he goes bareheaded, and has it on again after.
func _manners() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 28})
	_prizes().give("cone")
	_prizes().wear("nico", "cone")
	await frames(4)
	room().set_cutscene(true)
	await frames(4)
	check(nico().hat == "", "manners: off when a scene begins")
	room().set_cutscene(false)
	await frames(4)
	check(nico().hat == "cone", "manners: on when it is over")
	await w.change_room("int_diner", "west")
	await frames(20)
	check(nico().hat == "cone" or nico().hat == "", "manners: the diner has seen worse")
	await w.change_room("oq_kettle", "x:700")
	await frames(20)
	check(nico().hat == "cone", "manners: outside he has it on")
	GameState.stage = "a4_date"
	await w.change_room("oq_kettle", "x:600")
	await quiet_moment()
	check(not room().cutscene and nico().hat == "", "manners: not on their evening, not even while they only walk (%s)" % nico().hat)
	GameState.stage = "epilogue"
	await w.change_room("oq_kettle", "x:700")
	await frames(20)
	check(nico().hat == "cone", "manners: and the next day it is back")
	_prizes().wear("nico", "crown")
	check(GameState.worn("nico") == "cone", "manners: nobody wears what is not his")

func _useful() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 28})
	var bag := GameState.bag_size()
	_prizes().give("pocket")
	check(GameState.bag_size() == bag + 1, "useful: the pocket holds one more")
	GameState.after.prizes.erase("pass")
	check(w.bus_fare() > 0, "useful: the bus costs")
	_prizes().give("pass")
	check(w.bus_fare() == 0, "useful: and with the pass it does not")
	GameState.hp = 40
	check(not _prizes().sip(room()) and GameState.hp == 40, "useful: no thermos, no coffee")
	_prizes().give("thermos")
	check(_prizes().sip(room()) and GameState.hp == 40 + roundi(GameState.max_hp() * 0.15), "useful: a sip gives 15 percent back (%d)" % GameState.hp)
	GameState.hp = GameState.max_hp()
	check(not _prizes().sip(room()) and GameState.hp == GameState.max_hp(), "useful: nobody drinks when he is well")

## A record plays in the street and nowhere it is not wanted.
## What the tickets are for is said twice: after his first calls, when there is no fair yet, and when the hat tree stands there. Once each.
func _told() -> void:
	var early := Act4Part.short("tickets early", 3)
	var tree := Act4Part.short("prize tree", 9)
	check(early != tree and early.begins_with("3 ") and tree.begins_with("9 "), "told: there are two sentences (%s / %s)" % [early, tree])
	await start("oq_kettle", "x:700", "underline", ["calls_told", "tess_roof_done"], {"level": 14})
	GameState.after["purse"] = {"tickets": 3, "ever": 3}
	for go in [["cm_canalwalk", 1], ["oq_kettle", 0]]:
		await w.change_room(go[0], "x:500")
		await quiet_moment()
		var heard := await until(func(): return _toast(early), 300)
		check(heard == (go[1] == 1), "told: before the fair, in %s: %s" % [go[0], heard])
		await until(func(): return not _toast(early), 600)
	await evening("oq_kettle", "x:700", {"lamps": 28})
	GameState.after["purse"] = {"tickets": 9, "ever": 9}
	for go in [["cm_canalwalk", 1], ["oq_kettle", 0]]:
		await w.change_room(go[0], "x:500")
		await quiet_moment()
		var heard := await until(func(): return _toast(tree), 300)
		check(heard == (go[1] == 1) and not _toast(early), "told: when the tree stands there, in %s: %s" % [go[0], heard])
		await until(func(): return not _toast(tree), 600)
	# told again: whoever knows the tree is not promised a fair
	for knows in ["ah_prizes", "ah_tree_told"]:
		await start("oq_kettle", "x:700", "underline", ["calls_told", "tess_roof_done", knows], {"level": 22, "ng": 1})
		GameState.after["purse"] = {"tickets": 214, "ever": 214}
		await w.change_room("cm_canalwalk", "x:500")
		await quiet_moment()
		check(not await until(func(): return _toast(Act4Part.short("tickets early", 214)), 300), "told: in a story told again he knows it (%s)" % knows)

func _toast(text: String) -> bool:
	return w.hud.toast_box.get_children().any(func(c): return _has(c, text))

func _has(n: Node, text: String) -> bool:
	return (n is Label and n.text == text) or n.get_children().any(func(c): return _has(c, text))

func _songs() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 28})
	var plain: String = _prizes().song(Content.room("oq_kettle"), "old_quarter")
	_prizes().give("rec_tide")
	_prizes().wear("song", "rec_tide")
	check(plain == "old_quarter" and _prizes().song(Content.room("oq_kettle"), "old_quarter") == "canal_market", "songs: his record plays in the street")
	check(_prizes().song(Content.room("int_diner"), "safe_hub") == "safe_hub", "songs: not in the diner")
	check(_prizes().song(Content.room("sx_salt"), "line") == "line", "songs: not under the harbor")
	GameState.stage = "a4_date"
	check(_prizes().song(Content.room("bw_midway"), "boardwalk") == "boardwalk", "songs: nor on their evening at the pier, when it is told again")
	GameState.stage = "epilogue"
	_prizes().wear("song", "")
	check(_prizes().song(Content.room("oq_kettle"), "old_quarter") == "old_quarter", "songs: and off again")
