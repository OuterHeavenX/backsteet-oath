extends "res://tests/after_base.gd"
## Nobody is safe behind a crate. In every room with room to fight, Nico stands close to one side of everything solid, a man comes from
## the other side, and he has to get round it and strike (Enemy._past, Room.feet). Until 1.8.0 only the tower's staff looked where they
## were going: in 180 of 367 places nobody reached him within a quarter of a minute.
##
## WHO=rats_flanker sends somebody else than a brawler, ROOMS=a,b looks at these rooms only (in part "one").

const PARTS := ["one", "two", "three", "four", "run_up", "coming"]
const SOON := 900                      # ticks
## Not here: an open car without an edge, and houses in which nobody fights.
const NOT := ["ul_train"]
const HALLS := ["up_lobby", "wh_floor"]

var places := 0
var slowest := 0

func _one() -> void:
	await _quarter(0)

func _two() -> void:
	await _quarter(1)

func _three() -> void:
	await _quarter(2)

func _four() -> void:
	await _quarter(3)

func _quarter(no: int) -> void:
	var only := OS.get_environment("ROOMS").split(",", false)
	var rooms: Array = Content.rooms.keys().filter(func(id): return not id in NOT and (id in HALLS or not Content.rooms[id].get("interior", false)))
	rooms.sort()
	if not only.is_empty():
		rooms = Array(only) if no == 0 else []
	for i in rooms.size():
		if only.is_empty() and i % 4 != no:
			continue
		await _room_of(rooms[i])
	print("NOTE  %d places, the longest way took %d ticks" % [places, slowest])
	check(places > (0 if not only.is_empty() else 60), "there was something to walk round (%d)" % places)

## Can he stand there?
func _free(p: Vector2) -> bool:
	return not room().point_blocked(p, 8.0) and p.x > room().edge_west() + 14.0 and p.x < room().edge_east() - 14.0

func _room_of(id: String) -> void:
	await evening(id, "x:%d" % int(float(Content.rooms[id].get("width", 800)) * 0.5), {"level": 18})
	kill_all()
	await frames(3)
	SceneFlow.busy = true
	var who := OS.get_environment("WHO") if OS.get_environment("WHO") != "" else "dogs_brawler"
	for foot: Rect2 in room().feet().duplicate():
		if foot.size.x > 500.0:            # a rail or a kerb along the whole street
			continue
		for at in [Vector2(-1, 26), Vector2(1, 26), Vector2(-1, 11), Vector2(1, 11)]:      # which side, and how close: a step away, or right against it
			var west: bool = at.x < 0
			var y := clampf(foot.get_center().y, room().walk_top + 3.0, room().walk_bot - 3.0)
			var here := Vector2(foot.position.x - at.y if west else foot.end.x + at.y, y)
			var from := Vector2(foot.end.x + 60.0 if west else foot.position.x - 60.0, y)
			if not _free(here) or not _free(from):
				continue
			kill_all()
			nico().position = here
			var e: Enemy = room().spawn_enemy(who, from)
			e.position = from
			var hits := [0]
			var count := func(_a, _b, _c, _d): hits[0] += 1
			room().nico_hit.connect(count)
			var t := 0
			while t < SOON and hits[0] == 0 and is_instance_valid(e):
				nico().hp = nico().max_hp
				nico().vel = Vector2.ZERO
				await frames(1)
				t += 1
			room().nico_hit.disconnect(count)
			places += 1
			slowest = maxi(slowest, t)
			check(hits[0] > 0, "%s: whoever stands %d %s of what stands at %s is found (he waits at %s, %s)" % [id, at.y, "west" if west else "east", foot.get_center().round(),
				e.position.round() if is_instance_valid(e) else "nowhere", e.state if is_instance_valid(e) else "gone"])
			await frames(2)
	kill_all()
	SceneFlow.busy = false

## A charge and a leap need their run-up, also when a crate stands where they would begin: nobody runs into him from arm's length.
func _run_up() -> void:
	await evening("oq_brickrow", "x:1000", {"level": 18})
	kill_all()
	await frames(3)
	SceneFlow.busy = true
	var crate := Rect2()
	for foot: Rect2 in room().feet():
		if foot.size.y >= 10.0 and foot.get_center().y > 270.0 and foot.position.x > 300.0:
			crate = foot
			break
	check(crate.has_area(), "run_up: a crate stands in the street")
	for blow in [["e_charge", 130.0, 60.0], ["e_jump_kick", 78.0, 46.0]]:          # the middle of its reach, where the crate is, and the least
		for side in [-1.0, 1.0]:
			kill_all()
			var here := Vector2(crate.get_center().x - side * blow[1], crate.get_center().y)
			var e: Enemy = room().spawn_enemy("dogs_brawler", here + Vector2(side * 30.0, 2.0), {"attacks": [[blow[0], 1]]})
			var began := 0
			var least := INF
			var was := ""
			for t in 900:
				nico().position = here
				nico().vel = Vector2.ZERO
				await frames(1)
				if not is_instance_valid(e):
					break
				if e.state == "attack" and was != "attack" and int(e.atk.startup) == int(Content.attack(blow[0]).startup) and e.atk.get("air", false) == Content.attack(blow[0]).get("air", false):
					began += 1
					least = minf(least, absf(e.position.x - here.x))
				was = e.state
			check(began > 0, "run_up: %s is still used with a crate %d away (%d)" % [blow[0], int(side * blow[1]), began])
			check(least > float(blow[2]) - 6.0, "run_up: %s never begins closer than its run-up (%.0f of %.0f)" % [blow[0], least, blow[2]])
	kill_all()
	SceneFlow.busy = false

## Whoever comes into the picture, or back into it, walks round what stands there as well: a pole at the edge of it kept him outside.
func _coming() -> void:
	var seen := 0
	for id in ["rw_dock", "oq_kettle", "iy_spur", "ul_tunnel"]:
		await evening(id, "x:700", {"level": 18})
		kill_all()
		await frames(3)
		SceneFlow.busy = true
		var feet: Array = room().feet().filter(func(f): return f.size.x < 90.0 and f.position.x > 660.0 and f.end.x < room().width - 90.0)
		for foot: Rect2 in feet.slice(0, 4):
			for way in ["entering", "leash"]:
				kill_all()
				nico().position = room().clamp_ground(Vector2(foot.position.x - 330.0, 290.0))
				await frames(90)                 # the picture follows him
				var from := Vector2(foot.end.x + 30.0, clampf(foot.get_center().y, room().walk_top + 3.0, room().walk_bot - 3.0))
				if room().cam_right() - 40.0 > foot.position.x or room().point_blocked(from, 9.0):
					continue
				var e: Enemy = room().spawn_enemy("dogs_brawler", from)
				e.position = from
				e.set(way, true)
				seen += 1
				check(await until(func(): return e.position.x < foot.position.x - 8.0, 480), "coming: %s, %s: he gets past what stands at %s (he is at %s)" % [id, way, foot.get_center().round(), e.position.round()])
		SceneFlow.busy = false
	kill_all()
	check(seen >= 8, "coming: there was something to walk round (%d)" % seen)
