extends AfterPart
## WHAT GOES ON MEANWHILE (docs/AFTER_HOURS.md, The story): every scene and every conversation of the evenings that is not a call, a
## bout or a ride. Data and words: data/after/story.json; the staging of every scene: docs/after_hours/4_story.md. This file has the
## beginnings, the moments at the booth, twenty-five, fifty and seventy-five lamps and what people say; callers.gd has the drummer and
## the stationmaster; opening.gd the letters, Opening Day, the roof and the wedding. All three write into one book, GameState.after.story.
##
## A scene is a function of its name, `func ah_list(room)`. Which one is due stands in own.due, [scene, room, condition], asked from the
## top; one scene at most in a visit. A scene sets its flag or its place in the book BEFORE its first box, so nobody who skips it or
## closes the game loses more than the words.
##
##   After.parts.story.due("int_records")          the scene that is due there now, "" = none
##   await After.parts.story.ah_visit(room)        plays it (the event of every room; NEXT CALL asks for it directly)
##   await After.parts.story.after_bout(room)      after every main event and every open ring, before the lights go up
##   After.parts.story.line3()                     the wordless card: the scene behind it, "" = nobody is on the line

const LETTERS := 12

# ---------------------------------------------------------------- what is due
## Nothing begins while somebody fights, runs or leads somebody by the hand.
func quiet(room) -> bool:
	return valid(room) and not GameState.quiet_streets() and not room.combat_active() and not Story.ladder_active and not Story.sparring \
		and not GameState.stage in ["a4_tell", "a4_date", "a4_sunrise"]

func due(room_id: String) -> String:
	return _first(own().get("due", []).filter(func(row): return row[1] == room_id), 2)

func line3() -> String:
	return _first(own().get("line3", []), 1)

func _first(rows: Array, at: int) -> String:
	for row in rows:
		if After.wants(str(row[0])) and GameState.check(str(row[at])):
			return str(row[0])
	return ""

## Every visit to a room of the list, once he is in it. True = something was played.
func ah_visit(room) -> bool:
	_visits(room)
	if not quiet(room) or (After.job != null and After.job != After.parts.get("calls")):
		return false
	var id := due(str(room.room_id))
	return id != "" and await After.on_event(room, id)

func after_bout(room) -> bool:
	var id := _first(own().get("after_bout", []), 1)
	return id != "" and await After.on_event(room, id)

# ---------------------------------------------------------------- what counts by itself
## So many visits, so many calls since something: conditions like ah:home>=4 wait for them.
func _visits(room) -> void:
	for row in [["int_records", "home"], ["int_diner", "opened"]]:
		if room.room_id == row[0] and int(book().get(row[1], 0)) > 0:
			book()[row[1]] = int(book()[row[1]]) + 1

func _ready() -> void:
	(func():
		var calls: Node = After.parts.get("calls")
		if calls != null:
			calls.ended.connect(func(_won): _count_calls())).call_deferred()

func _count_calls() -> void:
	for row in [[4, "since4"], [8, "since8"]]:
		if int(book().get("drum", 0)) >= row[0]:
			book()[row[1]] = int(book().get(row[1], 0)) + 1

## Letters: `found` and `given` are twelve bits each.
func letter(key: String, no: int) -> bool:
	return int(book().get(key, 0)) & (1 << (no - 1)) != 0

func set_letter(key: String, no: int) -> void:
	book()[key] = int(book().get(key, 0)) | (1 << (no - 1))

## The first letter that nobody has found yet, 0 = all are found. The twelfth is found when eleven are delivered (opening.gd).
func next_letter() -> int:
	for i in range(1, LETTERS):
		if not letter("found", i):
			return i
	return 0

## The way to a letter's lamp (the map asks here, see lamps.gd): opening.gd knows whose letter it is.
func lamp_way(l: Dictionary) -> Dictionary:
	var letters: Node = After.parts.get("opening")
	return letters.letter_way(l) if letters != null and letters.has_method("letter_way") else {}

# ---------------------------------------------------------------- words
func objective() -> String:
	for row in own().get("objectives", []):
		if GameState.check(str(row[0])):
			return str(row[1])
	return ""

func fill(text: String) -> String:
	var t := int(book().get("told_drum", 0))
	var n: int = After.lamps.count() if After.lamps != null else 0
	return text.replace("{told_drum}", "%d:%02d" % [t / 60, t % 60]).replace("{lamps}", str(n)).replace("{lamps_less}", str(100 - n))
