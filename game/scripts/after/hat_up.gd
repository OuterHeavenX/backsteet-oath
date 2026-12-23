extends HatMan
## Mr. Lisle, YOUR TABLE: "After you, sir." He bows and does not begin. Whoever strikes him now has a quarter of it and an answer with the tray;
## whoever keeps his hands to himself for a moment and a half sees him begin, miss, and stand there open. From two thirds of his health on
## a waiter brings him covered dishes, and he sends the covers along the lane. His men stand in line until he has finished.

const TABLE := Vector2(1240, 236)

var bowing := false
var answered := 0
var _dish := 0                       # courses that are still to come before the next bow
var _waiter: NPC = null
var _table: AfterThing = null

func wears() -> String:
	return "swan"

func due() -> int:
	return 70

func start() -> void:
	clock = 50
	room.token_gate = func(_e): return 0 if fighting() and trick_on and open == 0 else -1

func dress(r: Node) -> void:
	_table = AfterThing.put(r, "laid_table", TABLE, {"size": Vector2(60, 40)})

## Between two bows he only looks for a proper distance.
func each() -> bool:
	var p := nico()
	var d := p.position - b.position
	if absf(d.x) > 76.0 or absf(d.y) > 10.0:
		go(Vector2(p.position.x - signf(d.x) * 56.0, p.position.y), speed())
	else:
		halt("")
		face(d.x)
	return true

func trick() -> void:
	if frac() <= 0.667 and _dish <= 0:
		_dish = 2
		await _course()
		return
	_dish -= 1
	var p := nico()
	var side := signf(b.position.x - p.position.x)
	goal = Vector2(p.position.x + (side if side != 0.0 else 1.0) * 52.0, p.position.y)
	pace = speed() * 1.3
	if not await when(func(): return goal == Vector2.INF, 100) and not fighting():
		return
	goal = Vector2.INF
	face(nico().position.x - b.position.x)
	bowing = true
	mid(0)
	var how := await hold("bow", int(kind.n("up_waits", 90.0)))
	bowing = false
	if how == "hit":
		await _answer()
	elif how == "done":
		await _begins()

## "If sir insists..."
func _answer() -> void:
	answered += 1
	count("answered")
	if not await when(func(): return b.can_act(), 120):
		return
	mid(1)
	face(nico().position.x - b.position.x)
	strike("nc_tray")
	if answered == 3:
		kind.calls.world.hint(Act4Part.short("hat let him"), 6.0)
	await when(func(): return b.state != "attack", 120)

## Three quick steps, and nobody is there.
func _begins() -> void:
	count("begins")
	var way := 1.0 if b.facing > 0 else -1.0
	Audio.sfx("slippers", -4.0)
	goal = Vector2(clampf(nico().position.x + way * 54.0, room.edge_west() + 14.0, room.edge_east() - 14.0), b.position.y + (9.0 if b.position.y < 300.0 else -9.0))
	pace = 230.0
	if not await when(func(): return goal == Vector2.INF or not b.can_act(), 60) and not fighting():
		return
	goal = Vector2.INF
	Audio.sfx("whiff")
	b.facing = int(way)
	room.spawn_fx("sweat", Vector2(8, -b.height), 0.0, b, 30)
	trick_on = false
	gape(120, "dizzy")

func hurt(attacker: Actor, d: Dictionary, raw: float) -> float:
	raw = super.hurt(attacker, d, raw)
	return raw * kind.n("up_bow", 0.25) if raw > 0.0 and bowing else raw

## He is not thrown over while he bows: he takes note.
func soften(d: Dictionary) -> Dictionary:
	if not bowing or not d.get("knockdown", false):
		return d
	var res := d.duplicate()
	res["knockdown"] = false
	res["hitstun"] = 20
	return res

# ---------------------------------------------------------------- the course
func _course() -> void:
	var side := 1.0 if b.position.x >= nico().position.x else -1.0
	var x: float = room.cam_right() + 20.0 if side > 0.0 else room.cam_left() - 20.0
	_waiter = room.spawn_npc("nc_waiter", "desk_brawler", Vector2(x, b.position.y - 2.0), {"mode": "idle", "talk": false})
	_waiter.rest_pose = "walk"
	pose = "stand"
	var was := hits
	while fighting() and is_instance_valid(_waiter):
		var to := b.position + Vector2(side * 24.0, -2.0)
		_waiter.facing = 1 if to.x > _waiter.position.x else -1
		_waiter.position = _waiter.position.move_toward(to, 2.6)
		if _waiter.position.distance_to(to) < 3.0 or hits != was:
			break
		await b.get_tree().physics_frame
	if fighting() and hits == was:
		face(nico().position.x - b.position.x)
		mid(2)
		_serve()
		pose = "throw"
		await ticks(70)
	_leaves()

func _serve() -> void:
	count("dish")
	var y: float = clampf(nico().position.y, room.walk_top + 9.0, room.walk_bot - 9.0)
	var x0: float = b.position.x if b.facing > 0 else maxf(room.edge_west(), room.cam_left())
	var x1: float = minf(room.edge_east(), room.cam_right()) if b.facing > 0 else b.position.x
	var h := LaneHazard.strip(room, Rect2(x0, y - 9.0, maxf(40.0, x1 - x0), 18.0), marked({"warn": 70, "front": 360.0, "arrow": Vector2(b.facing, 0),
		"team": Actor.TEAM_PLAYER, "share": 0.06, "kb": 80.0, "launch": 110.0, "sfx": "throw"}))
	HatMan.Flyer.along(room, h, "cloche", 26.0)
	Audio.sfx("plates", -6.0)

func _leaves() -> void:
	if _waiter != null and is_instance_valid(_waiter):
		walks_off(_waiter, 110.0)
	_waiter = null

func end() -> void:
	room.token_gate = Callable()
	bowing = false

# ---------------------------------------------------------------- a party of two
func curb() -> Vector2:
	return room.clamp_ground(TABLE + Vector2(46.0, 6.0))

func beside(_at: Vector2) -> Vector2:
	return room.clamp_ground(TABLE + Vector2(-46.0, 6.0))

func rests() -> String:
	return "stand"

## Nico sits down. After a while the other chair is pulled out as well.
func act(word: String) -> void:
	kind.hands(true)
	if not await kind.gesture(word, TABLE + Vector2(-46.0, 6.0)):
		return
	nico().position = TABLE + Vector2(-22.0, -1.0)
	nico().facing = 1
	kind.hands(true, "sit")
	Audio.sfx("wood_knock", -8.0)
	var g: Sprite2D = room.vis.new_glow(52.0)
	room.vis.paint_glow(g, Color(1.0, 0.78, 0.44), 0.5)
	g.position = Vector2(0, -44)
	_table.add_child(g)
	if not await kind.wait(120):
		return
	Audio.sfx("wood_knock", -8.0)
	b.position = TABLE + Vector2(24.0, -1.0)
	for way in [1, -1, 1, -1]:
		b.facing = way
		if not await kind.wait(18):
			return
	b.scripted_anim = "one_knee"
	Audio.sfx("cloth", -6.0)
	await kind.wait(70)
