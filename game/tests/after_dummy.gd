extends AfterPart
## A piece of the evenings that only the tests have: it counts what it is asked and does nothing.

var asked := 0
var dressed: Array = []
var here := ""            # the room a saved ride goes on in
var falls := 0

func dress(room: Node) -> void:
	dressed.append(str(room.room_id))
	room.close_street(["east"])

func resumes(room_id: String) -> bool:
	asked += 1
	return room_id == here

func knocked_out(room: Node) -> bool:
	falls += 1
	run += 1
	await wait(room, 0.2)
	get_up(room, 0.5)
	return true
