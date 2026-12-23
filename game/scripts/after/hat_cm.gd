extends HatMan
## Barney Weems, THE ADMIRAL: he draws a chalk line across his footbridge, and whoever steps over it owes a dollar. Nico pays, and two
## mackerel come along his lane; over it in a jump is free. When a blow drives the admiral over his own line he stops and pays himself.
## At the end the money comes back, all of it.

const DEEP := 126.0
const BRIDGE := Vector2(252, 316)    # the planks between the two pieces of water

var lines: Array = []                # Chalk
var paid := 0
var _fish: LaneHazard = null
var _rest := 0
var _told := 0
var _broken := 0                     # so often a blow has come between him and his line

class Chalk extends Node2D:
	var top := 252.0
	var tall := 64.0
	var share := 1.0:
		set(v):
			share = v
			queue_redraw()
	var here := {}                   # who stood on which side at the last tick

	func _ready() -> void:
		z_index = -6
		RenderingServer.canvas_item_set_custom_rect(get_canvas_item(), true, Rect2(-20, 0, 40, tall))
		RenderingServer.canvas_item_set_clip(get_canvas_item(), true)

	func tick() -> void:
		pass

	func _draw() -> void:
		if share <= 0.0:
			return
		if SpriteLib.draw_thing(self, "chalk_line", 0, Vector2.ZERO, Color(1, 1, 1, share)):
			return
		for i in int(tall / 5.0) + 1:
			var x := 1.6 * sin(i * 1.9)
			draw_line(Vector2(x, i * 5.0), Vector2(1.6 * sin((i + 1) * 1.9), i * 5.0 + 5.4), Color(0.97, 0.96, 0.90, 0.85 * share), 4.0 - (i % 3) * 0.6, true)

func wears() -> String:
	return "admiral"

func blows() -> Array:
	return [["nc_lowsweep", 1.0], ["nc_broom", 1.2]]

func due() -> int:
	return 600 if _broken == 0 else 90

func dress(r: Node) -> void:
	AfterThing.put(r, "tin_dollar", r.clamp_ground(b.position + Vector2(34.0, -14.0)))

func start() -> void:
	clock = 40

## He sets his heel down and draws the line where he stands. A blow stops him, but not three times.
func trick() -> void:
	b.facing = 1 if nico().position.x > b.position.x else -1
	if _broken < 2 and await hold("sweep", 30) != "done":
		_broken += 1
		return
	if _broken >= 2:
		if not await when(func(): return b.can_act(), 180):
			return
		pose = "sweep"
		if not await ticks(30):
			return
	_broken = 0
	while lines.size() >= 2:
		var old: Node2D = lines.pop_front()
		if is_instance_valid(old):
			room.remove_thing(old)
	draw_line_at(b.position.x + b.facing * 22.0)
	kind.speak(b, Act4Part.short("hat toll"))

func draw_line_at(x: float) -> Chalk:
	var c := Chalk.new()
	c.top = maxf(room.walk_top, BRIDGE.x) if x > 760.0 and x < 1160.0 else float(room.walk_top)
	c.tall = (BRIDGE.y if x > 760.0 and x < 1160.0 else float(room.walk_bot)) - c.top
	c.position = Vector2(x, c.top)
	room.add_thing(c)
	lines.append(c)
	Audio.sfx("paper_slide", -2.0)
	count("line")
	return c

func tick() -> bool:
	if fighting():
		_rest = maxi(0, _rest - 1)
		for c in lines:
			if is_instance_valid(c):
				_watch(c, nico())
				_watch(c, b)
	return super.tick()

func _watch(c: Chalk, a: Actor) -> void:
	var side := 1 if a.position.x > c.position.x else -1
	var was := int(c.here.get(a, side))
	if absf(a.position.x - c.position.x) < 3.0:
		return
	c.here[a] = side
	if side == was:
		return
	if a == b:
		if b.state in ["knockdown", "hurt"] and open == 0:
			_pays_himself()
	elif a.z < 6.0 and a.state != "knockdown":
		_toll(c)
	else:
		count("jumped")
		if a.state != "knockdown":
			mid(2, true)

func _toll(_c: Chalk) -> void:
	if GameState.cash > 0:               # out of an empty pocket he pays nothing, and gets nothing back
		paid += 1
		GameState.add_cash(-1)
	Audio.sfx("coin", -4.0)
	room.float_text(nico().position + Vector2(0, -52), Act4Part.short("hat dollar"), Color(0.98, 0.86, 0.40))
	count("toll")
	if _told < 2 or _rest == 0:
		_told += 1
		mid(0)
	if _rest > 0 or is_instance_valid(_fish) and not _fish.over_now:
		return
	_rest = 200
	var from := signf(b.position.x - nico().position.x)
	var y: float = clampf(nico().position.y, room.walk_top + 8.0, room.walk_bot - 8.0)
	var x0: float = maxf(room.edge_west(), room.cam_left())
	var x1: float = minf(room.edge_east(), room.cam_right())
	_fish = LaneHazard.strip(room, Rect2(x0, y - 9.0, x1 - x0, 18.0), marked({"warn": 70, "front": 330.0, "arrow": Vector2(-from, 0), "team": Actor.TEAM_PLAYER,
		"share": 0.05, "kb": 60.0, "launch": 110.0, "sfx": "throw"}))
	HatMan.Flyer.along(room, _fish, "fish", 30.0)
	HatMan.Flyer.along(room, _fish, "fish", 14.0)

## One dollar, to him, from him.
func _pays_himself() -> void:
	count("himself")
	gape(90, "talk")
	mid(1)
	Audio.sfx("coin", -2.0)

func end() -> void:
	if paid > 0:
		GameState.add_cash(paid)
		if out:
			room.float_text(nico().position + Vector2(0, -52), "+$%d" % paid, Color(0.98, 0.86, 0.40))
			Audio.sfx("cash", -6.0)
		paid = 0

## Three strokes of a shoe, and the line is a white cloud over the water.
func act(word: String) -> void:
	lines = lines.filter(func(c): return is_instance_valid(c))
	var c: Chalk = lines[-1] if not lines.is_empty() and absf(lines[-1].position.x - b.position.x) < 150.0 else draw_line_at(beside(b.position).x)
	await kind.calls.walk(room, nico(), room.clamp_ground(Vector2(c.position.x - 9.0, 280.0)), 95.0)
	if not kind.alive():
		return
	kind.hands(true)
	var wipe := func(i: int):
		c.share = 1.0 - (i + 1) / 3.0
		nico().facing = 1 if i % 2 == 0 else -1
		nico().calm["pose"] = "slide" if nico().has_pose("slide") else "kick"
		Audio.sfx("paper_slide", -1.0, 0.15)
		for k in 3:
			room.spawn_fx("dust", Vector2(c.position.x + (k - 1) * 9.0, c.position.y + 14.0 + i * 16.0), 2.0)
	if not await kind.gesture(word, Vector2(c.position.x, 280.0), 3, wipe):
		return
	kind.hands(true)
	for i in 4:
		room.spawn_fx("steam_puff", Vector2(c.position.x + i * 14.0, 250.0 - i * 6.0), 10.0 + i * 6.0)
		if not await kind.wait(12):
			return
