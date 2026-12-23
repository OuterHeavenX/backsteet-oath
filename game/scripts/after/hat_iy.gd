extends HatMan
## Sig Nyberg, OVERTIME: the works clock stopped at twenty to four, and he is off at four. When he gets to pull the chain on his helmet the
## shift changes: his men trot off and two fresh ones come. Whoever hits him while he pulls gets a "pfft", and everybody sits down for a
## break. He runs with his head down, too: into the floodlight, if Nico stands before it.

const MAST := 660.0

var shifts := 0
var _break := 0
var _hands: Array = []               # two who hammer at the back wall and mind nobody
var _run := false

func wears() -> String:
	return "whistle"

func blows() -> Array:
	return [["nc_wrench", 1.4], ["nc_safety", 1.0]]

func due() -> int:
	return 700

func dress(r: Node) -> void:
	for x in [232.0, 716.0]:
		var n: NPC = r.spawn_npc("nc_shift", "yard_brawler", Vector2(x, 228.0), {"mode": "idle", "talk": false, "facing": 1 if x < 400.0 else -1,
			"pose": "hammer"})
		if not n.has_pose("hammer"):
			n.rest_pose = "swing"
		n.set_meta("cutscene_active", true)
		_hands.append(n)

func start() -> void:
	clock = 200

func tick() -> bool:
	if fighting():
		_break = maxi(0, _break - 1)
		if _break == 1:
			for e in kind.standing():
				if e != b and e.hold:
					e.hold = false
					e.scripted_anim = ""
		if b.state == "attack" and b.atk_id == "nc_safety" and b.attack_phase() == 1 and absf(b.position.x - MAST) < 16.0 and b.position.y < 262.0:
			_mast()
	return super.tick()

func _mast() -> void:
	b.set_state("idle")
	b.vel = Vector2.ZERO
	Audio.sfx("metal_clang")
	room.shake(4)
	room.do_hitstop(5)
	count("mast")
	gape(90)

## He reaches for the chain. Three pairs of fresh men there are; then he pulls, and nobody comes.
func trick() -> void:
	b.wear_hat("whistle")
	Audio.sfx("chain_rattle", -6.0)
	room.spawn_fx("exclaim", Vector2(0, -b.height - 26.0), 0.0, b, 40)
	match await hold("victory", kind.warn(50)):
		"done":
			_shift()
		"hit":
			_pfft()

func _shift() -> void:
	b.wear_hat("whistle_on")
	Audio.sfx("whistle")
	Audio.sfx("train_horn", -12.0)
	count("shift")
	mid(0 if shifts < 3 else 2)          # the fourth time nobody comes
	if shifts < 3:
		shifts += 1
		for e in kind.standing():
			if e != b:
				e.lose_heart("")
		kind.due += 2
	pose = "victory"
	await ticks(50)
	if fighting():
		b.wear_hat("whistle")

## Everybody sits. He too.
func _pfft() -> void:
	count("pfft")
	Audio.sfx("valve", -4.0)
	room.spawn_fx("steam_puff", b.position, 60.0)
	mid(1)
	_break = 150
	for e in kind.standing():
		if e != b:
			e._release_token()
			e.pending_attack = ""
			e.hold = true
			e.scripted_anim = "beaten"
	gape(60, "beaten")

func strike(id: String) -> void:
	super.strike(id)
	if id == "nc_wrench":
		_only_if_it_comes(LaneHazard.ring(room, room.clamp_ground(b.position + Vector2(b.facing * 32.0, 0.0)), Vector2(30, 12),
			marked({"warn": 48, "share": 0.07, "skip": [b], "sfx": "weapon_hit_metal"})))

## The chain, and every hand in the yard stops, looks up and goes home. In the houses the lights go out.
func act(word: String) -> void:
	var at: Vector2 = kind.hat.position if is_instance_valid(kind.hat) else b.position
	kind.hands(true, "offer")
	if not await kind.gesture(word, at):
		return
	if is_instance_valid(kind.hat):
		kind.hat.pic.texture = SpriteLib.hat("whistle_on").texture
	Audio.sfx("whistle", 2.0, 0.0)
	Audio.sfx("train_horn", -4.0, 0.0)
	room.shake(3)
	for n in _hands:
		if is_instance_valid(n):
			n.rest_pose = ""
			n.facing = 1 if n.position.x < b.position.x else -1
	b.scripted_anim = "one_knee"
	if not await kind.wait(60):
		return
	Audio.sfx("windows_off")
	Night.level(room, maxf(0.35, room.vis.darkness - 0.16), 1.4)
	for n in _hands:
		if is_instance_valid(n):
			Audio.sfx("metal_clang", -14.0)
			walks_off(n, 74.0)
	await kind.wait(60)
