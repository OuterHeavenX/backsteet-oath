extends HatMan
## Johnny Encore, THE LAST ACT: an act goes off when they clap, and nobody clapped. For his finale the street goes dark, the dots of the mirror
## ball drift over the ground and gather where he will come down. After every landing, and after every number, he bows and waits: open.

const DOTS := 26

var _dots: Dots = null
var _light := 1.0

## The light of the ball on the ground: a cloud of dots that gathers over a mark.
class Dots extends Node2D:
	var mark: Node2D
	var k := 0.0                     # 0 = all over the street, 1 = on the mark
	var going := false
	var _t := 0

	func _ready() -> void:
		z_index = -4

	func tick() -> void:
		_t += 1
		if going:
			modulate.a -= 0.04
			if modulate.a <= 0.0:
				HatMan.let_go(self)
		queue_redraw()

	func _draw() -> void:
		for i in DOTS:
			var a := TAU * i / DOTS + _t * 0.012
			var wide := Vector2(cos(a) * (150.0 + 90.0 * sin(i * 2.3)), sin(a) * (34.0 + 22.0 * cos(i * 1.7)))
			var tight := Vector2(cos(a * 2.0) * 34.0, sin(a * 2.0) * 11.0)
			var c: Color = [Color(1, 1, 1), Color(0.55, 0.85, 1.0), Color(1.0, 0.55, 0.85)][i % 3]
			draw_circle(wide.lerp(tight, k * k * (3.0 - 2.0 * k)), 3.2 + (i % 3), Color(c, 0.75), true, -1.0, true)

func wears() -> String:
	return "mirror"

func blows() -> Array:
	return [["nc_spin", 1.0], ["nc_slaps", 1.3]]

func due() -> int:
	return 600

func start() -> void:
	clock = 220

func marks() -> Array:
	return [0.7, 0.35]

func attack_over(id: String) -> void:
	super.attack_over(id)
	if id == "nc_spin" and fighting():
		_bow()

func _bow() -> void:
	count("bow")
	gape(80, "victory")

func trick() -> void:
	mid(1)
	b.wear_hat("mirror_shut")
	_light = room.vis.darkness
	Night.level(room, 0.3, 0.3)
	Audio.sfx("lamp_off")
	Audio.sfx("drum_roll", -10.0)
	b.set_state("idle")
	b.invuln = 200
	pose = "victory"
	_dots = Dots.new()
	room.add_thing(_dots)
	_dots.position = nico().position
	if not await ticks(20):
		return
	b.visible = false
	room.spawn_fx("smoke", b.position, 20.0)
	count("finale")
	var h := LaneHazard.ring(room, nico().position, Vector2(44, 16), marked({"warn": 90, "lock": 40, "follow": nico(), "speed": 90.0, "share": 0.055,
		"skip": [b], "team": Actor.TEAM_PLAYER, "sfx": "slam"}))
	while fighting() and is_instance_valid(h) and h.t < h.warn:
		if is_instance_valid(_dots):
			_dots.position = h.position
			_dots.k = clampf(float(h.t) / h.warn * 1.25, 0.0, 1.0)
		var up := h.warn - h.t
		if up <= 14:
			b.visible = true
			b.position = h.position
			b.z = up * 14.0
			b.vz = 0.0
			b.scripted_anim = "jump"
		await b.get_tree().physics_frame
	if not fighting():
		return
	b.z = 0.0
	b.invuln = 0
	b.wear_hat("mirror")
	room.shake(3)
	room.spawn_fx("land_dust", b.position, 0.0)
	_lights_up()
	mid(0 if tricks % 2 == 1 else 2)
	_bow()

func _lights_up() -> void:
	if is_instance_valid(b):
		b.visible = true
	if is_instance_valid(_dots):
		_dots.going = true
	if _light < 1.0 and room != null:
		Night.level(room, _light, 0.3)

func end() -> void:
	b.z = 0.0 if not b.visible else b.z
	_lights_up()

func flies() -> bool:
	return false

## One pair of hands. Then a window claps along, and then the street.
func act(word: String) -> void:
	var clap := func(i: int):
		Audio.sfx("tuna_slap", -8.0, 0.12)
		nico().calm["pose"] = "cheer" if i % 2 == 0 else "offer"
		match i:
			0:
				b.scripted_anim = "one_knee"
			2:
				Audio.sfx("wood_knock", -4.0)
				room.call_from(Vector2(b.position.x - 90.0, 118.0), Act4Part.short("hat window"), 1.4)
				b.scripted_anim = "talk"
				kind.throw_hat()
			4:
				Audio.sfx("applause")
				room.call_from(Vector2(b.position.x + 80.0, 104.0), Act4Part.short("hat street"), 2.0)
	kind.hands(true, "offer")
	if not await kind.gesture(word, Vector2.INF, 5, clap):
		return
	kind.hands(true, "cheer")
	Night.level(room, 1.0, 1.0)
	if not await kind.wait(50):
		return
	b.scripted_anim = "victory"
	await kind.wait(130)
