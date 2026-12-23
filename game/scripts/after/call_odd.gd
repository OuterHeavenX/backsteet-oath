extends CallKind
## AN ODD CALL: nobody is struck in it. Somebody rings because of a cat, a star, a glove; about a minute, played slowly, and it leaves
## something behind in the city (odds.gd). Each of the twelve is a file of its own, odd_<id>.gd, with `extends OddCall` (odd_base.gd: what
## they share); this is only the kind that calls.gd knows. No gang, no record that runs out, no bell but the first, and it cannot be
## lost: whoever leaves the street or hangs up finds it on the board again.

var it: OddCall = null

func dress(_r: Node) -> void:
	it = load("res://scripts/after/odd_%s.gd" % str(row.id).trim_prefix("nc_odd_")).new()
	it.name = "One"
	it.k = self
	it.part = part
	it.r = r
	it.heat = heat
	add_child(it)
	room.close_street([], short("odd another"))
	it.dress()

func play() -> String:
	if nico.held != "":                  # nobody takes a lady's arm with a bat in his hand
		nico.drop_weapon()
	it.calm()
	var done: bool = await it.play()
	print("NOTE play gave ", done, " alive ", alive(), " tree ", is_inside_tree(), " mine ", part.mine(r), " valid ", part.valid(room), " state ", part.state)
	if not done or not alive():
		return "lost"
	it.finished()
	print("NOTE finished ", GameState.has_flag(str(it.row.id)))
	return "won"

func tick() -> void:
	if it != null:
		it.step()

func counter() -> Array:
	return it.head if it != null else ["", ""]

func share() -> float:
	return 0.0

func after(_won: bool) -> void:
	print("NOTE after ", _won)
	await it.after()

func clear() -> void:
	if it != null:
		it.clear()
		world_quiet(false)

## A scene that wants nothing on the screen but itself.
func world_quiet(on: bool) -> void:
	if Story.world != null and is_instance_valid(Story.world) and Story.world.hud != null:
		Story.world.hud.hush = on
