extends AfterPart
## For the tests: a story that has a moment at the booth and somebody on line three whenever the test wants one.

const AWAY := "never"            # she is always at home

var moment := ""
var silent := ""
var told: Array = []

func root() -> String:
	return "story"

func due(room_id: String) -> String:
	return moment if room_id == "int_records" else ""

func line3() -> String:
	return silent

func upstairs() -> bool:
	return false

func ah_visit(room) -> bool:
	var id := due(str(room.room_id))
	return id != "" and await After.on_event(room, id)

func ah_test_moment(room) -> void:
	moment = ""
	told.append(["moment", str(room.room_id), GameState.night])
	await wait(room, 0.3)

func ah_test_line(room) -> void:
	silent = ""
	told.append(["line", str(room.room_id)])
	await wait(room, 0.3)
