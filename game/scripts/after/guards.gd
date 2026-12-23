extends AfterPart
## The scenes of the first two guardians of Line 4 before and after their fight: Mr. Boggs in Salt Street, Miss Reed in Canal Low Level
## (Miss Crisp and Arthur: arthur.gd). line.gd asks for them by name. Words: sx_boggs, sx_boggs_after, sx_reed, sx_reed_after.
## Whoever has been beaten does not vanish: he sits there until he has said what he has to say, and as long as Nico stays.

func root() -> String:
	return "line"

func _begin(room: Node, b: Boss, face_to: int) -> void:
	var p: Player = room.player
	open(room, (b.position.x + p.position.x) * 0.5)
	Audio.sfx("boss_intro")
	b.facing = face_to
	p.facing = -face_to
	if p.state in ["walk", "run", "attack", "guard"]:
		p.set_state("idle")

## He walks up to talking distance; whoever is far away is not made to walk across the whole hall.
func _meet(room: Node, b: Boss, gap: float) -> bool:
	var p: Player = room.player
	var to: Vector2 = room.clamp_ground(b.position + Vector2(gap, 6))
	if p.position.x > to.x + 170.0:
		b.position = room.clamp_ground(p.position + Vector2(-gap - 150.0, 0))
		to = room.clamp_ground(b.position + Vector2(gap, 6))
	room.focus_camera((b.position.x + to.x) * 0.5)
	if p.position.distance_to(to) > 14.0 and not await walk(room, p, to, 110.0):
		return false
	face_each_other(p, b)
	return true

func intro_boggs(room: Node, bosses: Array) -> void:
	var b: Boss = bosses[0]
	_begin(room, b, 1)
	pose(b, "stand")
	if not await _meet(room, b, 96.0):
		return
	pose(b, "look_up")
	if not await wait(room, 0.5):
		return
	pose(b, "")
	if not await say(room, "sx_boggs"):
		return
	pose(b, "cap_fix")
	Audio.sfx("cloth", -8.0)
	if not await wait(room, 0.6):
		return
	pose(b, "")
	close(room)

func intro_reed(room: Node, bosses: Array) -> void:
	var b: Boss = bosses[0]
	_begin(room, b, 1)
	pose(b, "stand")
	if room.vis:
		room.vis.show_state("signal_green", true)      # the lamp she asks about
	if not await _meet(room, b, 104.0):
		return
	if not await say(room, "sx_reed"):
		return
	Audio.sfx("desk_bell", -4.0, 0.0)
	pose(b, "attention")
	if not await wait(room, 0.6):
		return
	pose(b, "")
	close(room)

# ---------------------------------------------------------------- after it
func beaten_boggs(room: Node) -> void:
	await _after(room, "boggs", "sit_tea", "sx_boggs_after", 520.0)

func beaten_reed(room: Node) -> void:
	await _after(room, "reed", "sit_wall", "sx_reed_after", 760.0)

func _after(room: Node, id: String, how: String, words: String, x: float) -> void:
	var p: Player = room.player
	open(room, p.position.x)
	if p.state in ["walk", "run", "attack", "guard"]:
		p.set_state("idle")
	var who := _seated(room, id, how, x)
	room.focus_camera((who.position.x + p.position.x) * 0.5 if absf(who.position.x - p.position.x) < 300.0 else who.position.x)
	var side := 1.0 if p.position.x >= who.position.x else -1.0
	if side * (p.position.x - who.position.x) > 90.0 or absf(p.position.x - who.position.x) < 34.0:
		if not await walk(room, p, room.clamp_ground(who.position + Vector2(side * 52.0, 14)), 120.0):
			return
	p.facing = -1 if side > 0.0 else 1
	who.facing = -p.facing
	if not await wait(room, 0.4) or not await say(room, words):
		return
	close(room)

## The one who sits there from the fight, or, when he had to leave the picture meanwhile, one who looks just like that.
func _seated(room: Node, id: String, how: String, x: float) -> Actor:
	for r in LineManners.Rest.here(room):
		if r.e is Boss and r.e.boss_id == id:
			r.arrive()
			return r.e
	var n := person(room, id, room.clamp_ground(Vector2(clampf(room.player.position.x - 60.0, x - 260.0, x + 500.0), 262)))
	pose(n, how)
	return n
