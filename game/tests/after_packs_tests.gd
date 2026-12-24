extends "res://tests/after_base.gd"
## The web version while the file of the seven new places (later4.pck, tools/export_web.py) has not arrived: every door that leads there
## waits behind the dark and gives him back to his street, nothing of a job stays behind, and as soon as the file comes he walks in. The
## same for a Night Call whose street lies in a later file. (That nothing outside those places asks for anything of the file is looked
## at by tidy() in after_base.gd, at the end of every evening of every suite.)

const PARTS := ["doors", "calls", "ways", "in_time"]

func _missing(rooms: Array) -> void:
	Packs.packs = [{"file": "none.pck", "size": 100, "rooms": rooms, "state": "loading", "got": 0, "pause": 0.0}]
	Packs.patience = 0.3

func _all_here() -> void:
	Packs.packs = []
	Packs.patience = 8.0

## The waiting screen stands there, he takes the offer to stay. Then he has himself in hand again, in the street he came from.
func _stays(what: String, from: String) -> void:
	if not await until(func(): return Packs._button != null and Packs._button.visible, 900):
		check(false, "%s: the screen offers to stay (%s, %s)" % [what, room().room_id, w.top_menu()])
		return
	check(Packs._screen.visible and get_tree().paused and (SceneFlow.is_black() or After.parts.calls._black != null), what + ": the street stands still behind the dark")
	check(Packs._button.text == "Stay here for now", "%s: he may stay (%s)" % [what, Packs._button.text])
	Packs._button.pressed.emit()
	check(await until(func(): return not w.transitioning and not SceneFlow.is_black() and nico() != null and nico().control_enabled, 600), what + ": he has the controls again")
	check(room().room_id == from, "%s: where he came from (%s)" % [what, room().room_id])
	await frames(30)
	tidy(what)

## Everything a finished game knows, so that no door is locked for another reason.
func _open_all() -> void:
	for f in ["calls_told", "bt_open", "sx_lift", "sx_hatch", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_sea_open", "sx_day"]:
		GameState.set_flag(f)

func _doors() -> void:
	var ways: Array = []
	for r in Content.rooms:
		if r in BELOW:
			continue
		for d in Content.rooms[r].get("doors", []):
			if d.to in BELOW:
				ways.append([r, d])
		for side in Content.rooms[r].get("exits", {}):
			check(not Content.rooms[r].exits[side].to in BELOW, "%s: an exit leads straight into a new place, that is not looked at here" % r)
	check(ways.size() >= 3, "there are doors: the pier, the vault, Arthur's stairs (%d)" % ways.size())
	for x in ways:
		var what := "%s, %s" % [x[0], x[1].label]
		_all_here()
		await evening(x[0], "x:%d" % int(x[1].x), {"level": 18, "lamps": 100})
		_open_all()
		await quiet_moment()
		_missing(BELOW)
		var d: Dictionary = room().door_at(nico())
		if d.is_empty():
			await put(float(x[1].x), room().walk_top + 6.0)
			d = room().door_at(nico())
		check(d.get("to", "") == x[1].to, "%s: he stands at the door (%s)" % [what, d])
		room().transition_cd = 0
		room().try_door(d)
		await _stays(what, x[0])
		room().transition_cd = 0
		room().try_door(d)
		await until(func(): return Packs._screen.visible, 300)
		Packs.packs[0].state = "ready"
		check(await until(func(): return room() != null and room().room_id == x[1].to and not w.transitioning, 900), "%s: the file has come, he walks in (%s)" % [what, room().room_id])
	_all_here()

## A call that rings in a district whose file is still on its way (New Game+), and a night that is about to begin.
func _calls() -> void:
	await evening("oq_kettle", "x:700", {"level": 18, "lamps": 14})
	GameState.set_flag("calls_told")
	var c: Node = After.parts.calls
	_missing(["up_velvet", "up_plaza", "up_incline"])
	c.take("nc_up_chairs", 0, true)
	await _stays("a call from uptown", "oq_kettle")
	check(c.state == "" and c.kind == null, "a call from uptown: nothing of it is left (%s)" % c.state)
	# the next one rings around the corner and is not touched by it
	var k: CallKind = await ring("nc_oq_suds", 0)
	check(k != null, "the one around the corner begins")
	c.give_up()
	await press_sheet("stay")
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("around the corner")
	_all_here()

## The button of the lamp map that leads to a lamp of the tent, of the line and of a letter: over the bus and through the same doors.
func _ways() -> void:
	for l in Content.after.lamps.lamps:
		if not l.place in ["big_top", "line_4"] or l.id in ["bt_2a", "bt_3a", "bt_4a", "bt_5a", "bt_6a", "bt_7a", "bt_8a"] or str(l.id).ends_with("b") or str(l.id).ends_with("c"):
			continue
		_all_here()
		await evening("oq_kettle", "x:700", {"level": 18, "lamps": 14, "cash": 50})
		_open_all()
		var way: Dictionary = After.lamps.way(l)
		if way.is_empty() or not way.get("do", Callable()).is_valid():
			continue
		_missing(BELOW)
		way.do.call()
		if await until(func(): return Packs._button != null and Packs._button.visible, 400):
			await _stays("the way to " + l.id, "oq_kettle")
			check(GameState.cash == 50, "the way to %s: and he has his fare back ($%d)" % [l.id, GameState.cash])
	_all_here()

## A file that a condition asks for has been fetched before that condition can hold for the first time: the telephone in the record shop
## rings in the third act of a first game, and nobody shall stand in the dark in the middle of that scene until 70 MB are there.
func _in_time() -> void:
	var text := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../tools/export_web.py"))
	var rows := RegEx.create_from_string("need=\"([^\"]+)\", fetch=\"(\\w+)\"").search_all(text)
	check(rows.size() == 1 and "calls_told" in rows[0].get_string(1).split(" | "), "in_time: one file waits for a condition, the calls (%d)" % rows.size())
	var fetched := GameState.stage_index(rows[0].get_string(2))
	await start("int_records", "south", "rooftops", ["-tess_raid_done", "-act4_done", "-tess_roof_done", "-tess_truth_told"])
	var rings := -1
	for st in Content.story.order:
		GameState.stage = st
		GameState.set_flag("tess_roof_done", GameState.check("stage>=underline"))
		GameState.set_flag("tess_raid_done", GameState.check("stage>=floodgate"))
		if rings < 0 and After.parts.story.due("int_records") == "ah_calls":
			rings = GameState.stage_index(st)
	check(rings > 0 and rings - fetched >= 3, "in_time: the file of the calls has some chapters to arrive (fetched from chapter %d on, she rings in %d)" % [fetched, rings])
