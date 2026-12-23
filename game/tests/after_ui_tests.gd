extends "res://tests/after_base.gd"
## The screens of the evenings on every shape of screen: nothing hangs over an edge, nothing lies on something else, every button is as
## large as a thumb and can be reached with the arrow keys alone, Back leads out.

const PARTS := ["sheet", "lost_sheet", "board", "prizes", "wardrobe", "pause", "plate", "large", "status", "cards", "cards_large"]
const SIZES := [Vector2i(1280, 720), Vector2i(1280, 960), Vector2i(1194, 834), Vector2i(2338, 1080)]

const SHEET := {"title": "THE WHALE HAS GOT THE TICKETS", "sub": "CALL 112, CANAL MARKET", "mark": "CLEAN",
	"marks": [["HANDLED", true], ["NOT ONE COUPON", true], ["BEFORE THE KETTLE", false]], "from": [18, 1204, 0], "xp": [461, 310], "cash": 1386,
	"tickets": 13, "third": ["HEAT", "10"], "rows": [["Shutters standing", "3 of 3"], ["Time", "12:41"], ["Longest round", "4"]],
	"lamps": ["nc_canal_market_1"], "quote": ["tess", "You were on the air for that. The whole of it. Say hello to eleven people."],
	"go": ["ANOTHER SERVICE", "next", "Bell and Low, a shutter"], "stay": ["STAY HERE", "stay"], "more": ["ONLY THE SECOND BOUT", "board"]}

## Opens the screen on every shape of window, looks at it, closes it. `open` puts it up.
func _on_all(what: String, open: Callable, ready: Callable = Callable()) -> void:
	for size in SIZES:
		get_tree().root.size = size
		InputPrompts.kind = "keyboard" if size.y == 720 else "touch"     # a television, two tablets, a phone
		await evening("bw_midway", "x:812", {"lamps": 40})
		GameState.after["purse"] = {"tickets": 128, "ever": 300}
		open.call()
		await frames(20)
		var m: Menu = w.top_menu()
		check(m != null, "%s: opens at %s" % [what, size])
		if m == null:
			continue
		if "_born" in m:
			m._born = 0                        # it counts real time, and here everything runs faster
		if ready.is_valid():
			await ready.call(m)
			await frames(4)
		await screen(m, "%s %dx%d" % [what, size.x, size.y])
		await key("ui_cancel")
		await frames(20)
		check(not is_instance_valid(m) or w.top_menu() != m, "%s: Back leads out of it" % what)
		w.close_all_menus()
		await frames(10)
	InputPrompts.kind = "keyboard"
	get_tree().root.size = Vector2i(1280, 720)

func _counted(m: Menu) -> void:
	m.hurry()
	m.armed_at = 0
	await frames(4)

func _sheet() -> void:
	await _on_all("sheet", func(): ResultSheet.ask(w, SHEET.duplicate(true)), _counted)
	await evening("bw_midway", "x:812", {"lamps": 40})
	var got := [""]
	_ask_sheet(got)
	await frames(10)
	check(got[0] == "", "sheet: it waits")
	for b in [w.top_menu().go, w.top_menu().stay, w.top_menu().more]:
		check(absf(b.size.x - 190.0) < 0.5, "sheet: %s keeps to its place (%s)" % [b.text, b.size])
	await key("ui_accept")
	check(got[0] == "" and w.top_menu() is ResultSheet and w.top_menu().done(), "sheet: the first press only finishes the counting")
	await key("ui_accept")
	check(got[0] == "" and w.top_menu() is ResultSheet, "sheet: a thumb that was still punching chooses nothing")
	w.top_menu().armed_at = 0
	await key("ui_accept")
	await frames(4)
	check(got[0] == "next", "sheet: then the mustard button answers (%s)" % got[0])

func _ask_sheet(got: Array) -> void:
	got[0] = await ResultSheet.ask(w, SHEET.duplicate(true))

func _lost_sheet() -> void:
	var d := SHEET.duplicate(true)
	d.merge({"lost": true, "title": "THE LINE WENT DEAD", "mark": "OFF THE HOOK", "marks": [], "lamps": [], "go": ["TRY AGAIN", "again"], "quote": ["tess", "I'm still here. Are you?"]}, true)
	d.erase("more")
	await _on_all("lost sheet", func(): ResultSheet.ask(w, d.duplicate(true)), _counted)

func _board() -> void:
	var cards: Array = []
	for i in 8:
		cards.append({"id": "c%d" % i, "head": "CANAL MARKET", "band": "#5ac8b8", "kind": "SHUTTER", "icon": "nc_shutter",
			"text": "They're back, and they want the scale. My scale. I have had it since my wedding.", "tag": "Sal Bianchi", "note": "Three streets",
			"pay": [0.13, 140, 4], "marks": [true, false, i % 2 == 0], "open": i != 2, "hot": i == 1})
	var foot := {"buttons": [["HEAT 10", "heat"]], "left": "128 TICKETS", "mid": "Kettle on until three."}
	for n in [3, 8]:
		await _on_all("board of %d" % n, func(): CardBoard.ask(w, {"title": "KETTLE STREET AFTER DARK", "sub": "1620 AM, three lines are lit", "focus": "c0", "cards": cards.slice(0, n), "foot": foot}))

func _prizes() -> void:
	await _on_all("prizes", func(): w.push_menu(PrizeMenu.new()))
	await _on_all("records", func(): w.push_menu(PrizeMenu.new()), func(m): m._tab("records"))
	await _on_all("useful", func(): w.push_menu(PrizeMenu.new()), func(m): m._tab("useful"))

func _wardrobe() -> void:
	await _on_all("wardrobe", _open_wardrobe)

func _open_wardrobe() -> void:
	for id in After.prizes.table():
		After.prizes.give(id)
	w.push_menu(PrizeMenu.wear_only())

func _pause() -> void:
	await _on_all("pause", func(): w.push_menu(PauseMenu.new()))

## The enamel plate of every lamp has room for its name and for whoever signed (hud.job draws both with fonts of 11 and 9).
func _plate() -> void:
	await evening("bw_midway", "x:812", {"lamps": 40})
	var l: Node = After.lamps
	for x in l.list():
		var words := Act4Part.short("lamp plate", l.number(x.id)).replace("{name}", str(x.name).to_upper())
		var under := Act4Part.short("lamp signed", 100).replace("{by}", l.signed(x)[0])
		var wide := maxf(UIKit.font_big.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x, UIKit.font_bold.get_string_size(under, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x)
		check(wide <= 342.0, "plate: %s is too long for its plate (%d)" % [x.id, wide])
	for large in [false, true]:                  # and on the result sheet, in front of the count, with two more behind it
		Settings.large_text = large
		for x in l.list():
			var s := ResultSheet.lamp_words([x.id, x.id, x.id])
			var n := ResultSheet.lamp_size(s)
			var wide := UIKit.font_big.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(n)).x
			check(wide <= ResultSheet.LAMP_WIDE and SheetKit.fs(n) >= 7, "plate: %s on the sheet, large text %s: %d wide in %d" % [x.id, large, wide, SheetKit.fs(n)])
	Settings.large_text = false

## With Settings, Large text: the same screens on a tablet, a wide one and a phone. Nothing hangs over the edge, nothing lies on another.
## The longest words on the cards of the tunnels and of the night's board, in both sizes of the text: they shrink before they are cut.
func _cards() -> void:
	await _longest(false)

func _cards_large() -> void:
	await _longest(true)

func _longest(large: bool) -> void:
	await evening("bw_midway", "x:812", {"lamps": 40})
	var recs = After.parts.line.records
	var rows: Dictionary = recs.rows()
	var by_length := func(key: String) -> Array:
		var ids := rows.keys()
		ids.sort_custom(func(a, b): return str(rows[a].get(key, "")).length() > str(rows[b].get(key, "")).length())
		return ids
	var ids: Array = []
	for key in ["does", "title", "by"]:
		for id in by_length.call(key).slice(0, 2):
			if not id in ids and ids.size() < 4:
				ids.append(id)
	var board = After.parts.calls.board
	var calls: Array = []
	for table in ["calls", "hats", "odd"]:
		for c in After.parts.calls.own()[table]:
			calls.append(After.parts.calls.find(c.id))
	check(calls.size() > 40, "cards: %d calls" % calls.size())
	calls.sort_custom(func(a, b): return str(a.card).length() > str(b.card).length())
	Settings.large_text = large
	UIKit.build_theme()
	var least := {}
	var note := func(what: String, px: int, words: String):
		if px < int(least.get(what, [99])[0]):
			least[what] = [px, words]
	for c in calls:
		note.call("a call", SheetKit.snug(UIKit.font_bold, str(c.card), 172.0, 11.0, 4, 32.0), str(c.card))
	for id in rows:
		note.call("what a record does", SheetKit.snug(UIKit.font_bold, str(rows[id].does), 172.0, 11.0, 5, 84.0), str(rows[id].does))
		note.call("whose it is", SheetKit.snug(UIKit.font_small, str(rows[id].by), 114.0, 9.0, 4, 42.0), str(rows[id].by))
	for what in least:
		check(least[what][0] >= 9 if what != "whose it is" else least[what][0] >= 8, "cards%s: %s is as small as %d (%s)" % [", large" if large else "", what, least[what][0], least[what][1]])
	var more := "_large" if large else ""
	await _on_all("records in the hand" + more, func(): CardBoard.ask(w, {"title": "Kettle Street After Dark", "sub": Act4Part.short("sx_hint_record"), "draw": recs._draw_card,
		"cards": ids.map(func(id): return {"id": id, "head": "%s   %s" % [rows[id].letter, rows[id].shelf], "note": Act4Part.short("rec out", rows[ids[0]].shelf), "tag": Act4Part.short("rec new")})}),
		func(_m): await snap("records%s_%d" % [more, get_tree().root.size.x]))
	await _on_all("the whole shelf" + more, func(): CardBoard.ask(w, {"title": "Kettle Street After Dark", "sub": Act4Part.short("sx_hint_record"),
		"cards": ids.map(func(id): return {"id": id, "head": rows[id].shelf, "icon": SpriteLib.icon(rows[id].disc), "text": rows[id].does, "note": rows[id].by})}),
		func(_m): await snap("shelf%s_%d" % [more, get_tree().root.size.x]))
	await _on_all("the night" + more, func(): CardBoard.ask(w, {"title": "KETTLE STREET AFTER DARK", "draw": board.paint,
		"cards": calls.slice(0, 2).map(func(c): return board.card(c)) + calls.slice(2, 4).map(func(c): return board.card(c, {"twists": ["rain", "shy"], "hot": true}))}),
		func(_m): await snap("night%s_%d" % [more, get_tree().root.size.x]))
	Settings.large_text = false
	UIKit.build_theme()

## Status & Bag with its four pages, in both sizes of the text.
func _status() -> void:
	for large in [false, true]:
		Settings.large_text = large
		UIKit.build_theme()
		for i in 4:
			await _on_all("status %s%s" % [StatusMenu.TABS[i], " large" if large else ""], func(): w.push_menu(StatusMenu.new()), func(m):
				m._set_tab(i)
				await frames(20)
				check(get_viewport().gui_get_focus_owner() == m.tab_buttons[i], "status: the frame is on %s" % StatusMenu.TABS[i])
				await snap("status_%d%s_%d" % [i, "_large" if large else "", get_tree().root.size.x]))
	Settings.large_text = false
	UIKit.build_theme()

func _large() -> void:
	Settings.large_text = true
	UIKit.build_theme()
	var long := SHEET.duplicate(true)
	long["from"] = [30, 6000, 9998]
	await _on_all("large sheet", func(): ResultSheet.ask(w, long.duplicate(true)), _counted)
	await _on_all("large hats", func(): w.push_menu(PrizeMenu.new()))
	await _on_all("large wardrobe", _open_wardrobe)
	await _on_all("large pause", func(): w.push_menu(PauseMenu.new()))
	await _on_all("large map", func(): w.push_menu(MapMenu.new()))
	Settings.large_text = false
	UIKit.build_theme()
