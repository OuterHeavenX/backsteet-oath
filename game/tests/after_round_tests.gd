extends "res://tests/after_base.gd"
## Nobody is safe behind a crate. In every room with room to fight, Nico stands close to one side of everything solid, a man comes from
## the other side, and he has to get round it and strike (Enemy._past, Room.feet). Until 1.8.0 only the tower's staff looked where they
## were going: in 180 of 367 places nobody reached him within a quarter of a minute.
##
## And whoever walks into the picture where something stands right at its edge comes in round it (part "edge"): until then he walked against
## it, and the wave stood still for forty seconds, until Room._watch_standstill sent him in from the other side.
##
## WHO=rats_flanker sends somebody else than a brawler, ROOMS=a,b looks at these rooms only (in part "one" and "edge").

const PARTS := ["one", "two", "three", "four", "edge", "net"]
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

## The edge of the picture lies on everything solid once, on both sides: he comes in from outside (as in a wave), or he was knocked out
## of the picture and wants back in, or he has had enough and goes home.
func _edge() -> void:
	var only := OS.get_environment("ROOMS").split(",", false)
	var rooms: Array = Content.rooms.keys().filter(func(id): return not id in NOT and (id in HALLS or not Content.rooms[id].get("interior", false)))
	rooms.sort()
	var late := 0
	for id: String in (rooms if only.is_empty() else Array(only)):
		await evening(id, "x:%d" % int(float(Content.rooms[id].get("width", 800)) * 0.5), {"level": 18})
		kill_all()
		await frames(3)
		SceneFlow.busy = true
		for foot: Rect2 in room().feet().duplicate():
			if foot.size.x > 500.0:
				continue
			for east: bool in [true, false]:
				var half: float = room().view_width() * 0.5
				var cam := (foot.end.x - 10.0 - half) if east else (foot.position.x + 10.0 + half)
				if cam < half or cam > room().width - half:      # the picture cannot end there
					continue
				var y := clampf(foot.get_center().y, room().walk_top + 3.0, room().walk_bot - 3.0)
				for how: String in ["comes in from", "wants back into the picture from", "goes home to"]:
					kill_all()
					room().cam_focus = cam
					room().cam_x = cam
					nico().position = Vector2(cam, room().free_y(cam))
					await frames(1)
					var home: bool = how == "goes home to"
					var x: float = room().cam_right() + 24.0 if east else room().cam_left() - 24.0
					if home:
						x = foot.position.x - 14.0 if east else foot.end.x + 14.0
					if room().point_blocked(Vector2(x, y), 8.0):
						continue
					var e: Enemy = room().spawn_enemy(OS.get_environment("WHO") if OS.get_environment("WHO") != "" else "dogs_brawler", Vector2(x, y))
					e.position = Vector2(x, y)
					e.leash = true
					e.entering = how == "comes in from"
					if home:
						e.lose_heart()
					var t := 0
					while t < 420 and is_instance_valid(e) and (home or not room().on_screen(e, -12.0)):
						nico().hp = nico().max_hp
						await frames(1)
						t += int(not room().cutscene)      # (a scene of the story may begin here: everybody stands still for it)
					places += 1
					slowest = maxi(slowest, t)
					late += int(t >= 420)
					check(t < 420, "%s: whoever %s the %s gets round what stands at %s (he is at %s, %s)" % [id, how, "east" if east else "west",
						foot.get_center().round(), e.position.round() if is_instance_valid(e) else "nowhere", e.state if is_instance_valid(e) else "gone"])
		room().cam_focus = -1.0
		kill_all()
		SceneFlow.busy = false
	print("NOTE  %d times, %d of them stood still, the longest way took %d ticks" % [places, late, slowest])
	check(places > (0 if not only.is_empty() else 200), "there was something at the edge (%d)" % places)

## And should somebody not come after all, whatever the reason: a fight of the story (an ambush on a parcel, the crew on the train) does not
## wait for him for ever, he starts afresh from the other side.
func _net() -> void:
	await evening("cm_gate", "x:700", {"level": 18})
	kill_all()
	await frames(3)
	SceneFlow.busy = true
	var over := [false]
	var fight := func():
		over[0] = await Story._fight(room(), ["dogs_brawler"], "", [1])
	fight.call()
	await until(func(): return not enemies().is_empty(), 60)
	var e: Enemy = enemies()[0]
	e.ai_speed = 0.0
	var side := signf(e.position.x - room().cam_x)
	check(not room().on_screen(e, 0.0), "net: he is outside, and he does not come (%s)" % e.position.round())
	await frames(int(room().patience) - 200)
	check(is_instance_valid(e) and signf(e.position.x - room().cam_x) == side and not over[0], "net: he gets his time")
	check(await until(func(): return signf(e.position.x - room().cam_x) == -side, 400), "net: then he comes in from the other side")
	kill_all()
	check(await until(func(): return over[0], 400), "net: and when he is beaten the fight is over")
	SceneFlow.busy = false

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
