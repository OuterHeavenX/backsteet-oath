extends "res://tests/after_play_tests.gd"
## Everything the data promises for the evenings after the story is kept, and by its own way.

const MINE := ["repaired"]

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

func _under(services: int, flags: Array, ever: Dictionary = {}) -> void:
	await evening("sx_landing", "x:500", {"level": 22, "lamps": 28, "after": {"line": {}, "line_ever": ever.merged({"services": services})}})
	for f in flags:
		GameState.set_flag(f)
