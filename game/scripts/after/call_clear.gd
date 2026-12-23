extends CallKind
## CLEAR THE CORNER: they stand together at something of their own and have not seen him. The second group comes, one man more, as soon
## as one of the first is left. Whoever puts the man in the hat down first sees half the fight walk home.

var due: Array = []                  # the groups that have not come yet: how many men each
var g := -1                          # the group that is here
var _seen := false
var _t := 0
var _loud_first := true              # the bell: every loud one went down before the others
var _x := 0.0

func dress(_r: Node) -> void:
	var three := int(row.get("men", 3 + (1 if heat >= 3 else 0)))
	due = [three]
	for i in int(row.get("groups", 3 if heat >= 5 else 2)) - 1:
		due.append(three + 1 if i == 0 else 3)
	_x = float(row.get("x", [row.at + n("far", 260.0)])[0])
	g = 0
	var ids := crew(due[0])
	var loud := ids.size() - 1
	for i in ids.size():
		var a := TAU * i / ids.size()
		var e := put(ids[i], Vector2(_x + cos(a) * 34.0, 268 + sin(a) * 22.0), {"group": 0, "hold": true, "loud": i == loud})
		e.facing = 1 if e.position.x < _x else -1

func play() -> String:
	while alive():
		await get_tree().physics_frame
		if not alive():
			return "lost"
		if g + 1 < due.size() and standing(g).size() <= (2 if heat >= 7 else 1):
			g += 1
			_come(due[g])
		elif g + 1 >= due.size() and standing().is_empty():
			return "won"
		if down() * 2 >= _all() and g > 0:
			tess("half")
		if g + 1 >= due.size() and standing().size() == 1:
			tess("last")
	return "lost"

func _all() -> int:
	var k := 0
	for m in due:
		k += int(m)
	return k

func _come(count: int) -> void:
	var ids := crew(count)
	for i in ids.size():
		send(ids[i], 1 if i % 2 == 0 else -1, {"group": g, "loud": i == ids.size() - 1})

func tick() -> void:
	_t += 1
	if _seen:
		return
	var first := standing(0)
	if _t > int(n("busy", 300.0)) or first.any(func(e): return not e.hold or absf(e.position.x - nico.position.x) < n("notice", 150.0)):
		_seen = true
		notice(0)
		shout()

func hearts() -> void:
	for e in men:
		if is_instance_valid(e) and (e.dead or e.counted) and not e.get_meta("loud", false) and not e.has_meta("fell"):
			e.set_meta("fell", true)
			if men.any(func(m): return is_instance_valid(m) and m.get_meta("loud", false) and not (m.dead or m.counted) and m.get_meta("group") == e.get_meta("group")):
				_loud_first = false
	super.hearts()

func share() -> float:
	return float(down()) / _all()

func care() -> Array:
	return [short("call bell loud"), 1 if _loud_first else 0]

func counter() -> Array:
	return [short("call count corner").replace("{n}", str(down())).replace("{all}", str(_all())), ""]
