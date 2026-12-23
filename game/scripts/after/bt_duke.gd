extends BtGuest
## Duke Brannigan, a chef's hat on and a string of sausages for a chain (docs/after_hours/2_bigtop.md 8.2). ORDER UP!: a pancake flies up
## out of the picture, a gold ring opens halfway between the two, and whoever stands in it when it comes down eats it. He walks there
## himself. At 75, 50 and 25 percent he whistles for his pups, never more than two of them.

const WHISTLES := [0.75, 0.5, 0.25]
const TURNS := [0, 1, 2, 1]          # the pancake in the air: flat, on edge, brown side up

var pancake: AfterThing
var pan: Pan
var ring: LaneHazard
var pups: Array = []
var _whistled := 0

func setup() -> void:
	super()
	words = "bt_duke"
	b.equip_weapon("sausages", 9999)

func due() -> int:
	return clock_of("pancake")

func clear() -> void:
	super()
	away(pancake)
	away(pan)
	away(ring)
	pancake = null
	pan = null
	ring = null

# ---------------------------------------------------------------- the pups
func update() -> void:
	super()
	if visit < 0 and _whistled < WHISTLES.size() and frac() <= float(WHISTLES[_whistled]):
		_whistled += 1
		_whistle()

func _whistle() -> void:
	Audio.sfx("whistle")
	world.bark(b, "duke_whistle")
	pups = pups.filter(func(e): return is_instance_valid(e) and not e.dead)
	var p := Pay.foes(7, 0)
	for row in [["dogs_brawler", "W"], ["dogs_thrower", "E"]]:
		if pups.size() < int(tn("pancake", "pups", 2.0)):
			pups.append(room.spawn_enemy(row[0], tent.GATES[row[1]] + Vector2(0, randf_range(-14, 14)),
					{"tier": p.tier, "hp_mult": p.hp, "power_mult": p.power, "drops": []}))

func tap_out() -> void:
	super()
	for e in pups:
		if is_instance_valid(e) and not e.dead:
			e.lose_heart()

# ---------------------------------------------------------------- ORDER UP!
func trick() -> void:
	tell(0)
	Audio.sfx("tell_heavy", -4.0, 0.0)
	act = "stand"
	pose = "throw"
	pan = Pan.new(b)
	pancake = AfterThing.put(room, "pancake", b.position + Vector2(b.facing * 14.0, 1.0), {"size": Vector2(16, 14), "color": Color("d79a45"), "lift": 40.0})
	Audio.sfx("whoosh")
	for i in 20:
		if not await ticks(1):
			return
		pancake.lift += 17.0
		pancake.frame = TURNS[(i / 3) % 4]
	pancake.visible = false
	var at := _middle()
	pancake.position = at + Vector2(0, 1)
	var r: Array = tent.own().get("lists", {}).get("pancake_r", [30, 13])
	ring = LaneHazard.ring(room, at, Vector2(float(r[0]), float(r[1])), {"warn": pair("pancake", "land"), "look": "gold", "cue": "close", "act": "mark"})
	tent.hint_once("bt_hint_1b")
	pose = ""
	spot = at + Vector2(signf(b.position.x - at.x) * 7.0, 0)
	gait = b.ai_speed
	act = "go"
	while ring.t < ring.warn:
		if not await ticks(1):
			return
		var left := ring.warn - ring.t
		pancake.visible = left <= 40
		pancake.lift = 30.0 + left * 8.0
		pancake.frame = TURNS[(left / 4) % 4]
	var his := _under(nico())
	var mine := _under(b)
	away(pan)
	away(ring)
	if his:
		await _he_eats()
	elif mine:
		await _i_eat()
	else:
		await _nobody_eats(at)

## Halfway between the two, at least `away` units from each. If they stand nose to nose it opens beside them, as fair as it can be.
func _middle() -> Vector2:
	var p := nico().position
	var mid := (p + b.position) * 0.5
	var least := tn("pancake", "away", 60.0)
	var best := Vector2(clampf(mid.x, 380, 900), clampf(mid.y, 236, 326))
	var best_v := INF
	for x in range(380, 901, 10):
		for y in range(236, 327, 10):
			var q := Vector2(x, y)
			var dn := q.distance_to(p)
			var db := q.distance_to(b.position)
			var v := q.distance_to(mid) + absf(dn - db) + 4.0 * (maxf(0.0, least - dn) + maxf(0.0, least - db))
			if v < best_v:
				best_v = v
				best = q
	return best

func _under(who: Actor) -> bool:
	return ring.holds(who) and not who.dead and not who.state in ["knockdown", "getup", "thrown", "carried"]

func _he_eats() -> void:
	var p := nico()
	away(pancake)
	Audio.sfx("eat")
	Audio.sfx("heal", -4.0)
	var more := mini(p.max_hp - p.hp, int(p.max_hp * tn("pancake", "nico", 0.1)))
	p.hp += more
	GameState.hp = p.hp
	GameState.stats_changed.emit()
	if more > 0:
		room.float_text(p.position + Vector2(0, -62), "+%d" % more, Color(0.5, 1, 0.5))
	tell(1)
	show.count("pancake")
	show.answer("duke")
	crowd("clap")
	await open_for(int(tn("pancake", "floor", 40.0)), "cower")       # there goes his breakfast

func _i_eat() -> void:
	away(pancake)
	Audio.sfx("eat")
	b.hp = mini(b.max_hp, b.hp + int(b.max_hp * tn("pancake", "duke", 0.05)))
	var eats := int(tn("pancake", "eats", 100.0))
	if await open_for(eats * 2 / 5, "talk"):                          # he chews
		tell(2)
		await open_for(eats * 3 / 5, "talk")

func _nobody_eats(at: Vector2) -> void:
	pancake.frame = 2
	pancake.lift = 5.0
	pancake.shake_t = 8
	Audio.sfx("tuna_slap", -8.0, 0.2)
	room.spawn_fx("dust", at, 0.0)
	tell(3)
	await open_for(int(tn("pancake", "floor", 40.0)), "cower")

## In place of the sausages, for as long as he looks after the breakfast.
class Pan extends Node2D:
	var who: Actor

	func _init(a: Actor) -> void:
		who = a
		a.visual.add_child(self)
		a.weapon_spr.visible = false
		_process(0.0)

	func _process(_d: float) -> void:
		if is_instance_valid(who):
			position = who.hand_point()
			rotation = deg_to_rad(who.hand_angle())

	func _draw() -> void:
		SpriteLib.draw_thing(self, "pan", 0)

	func _exit_tree() -> void:
		if is_instance_valid(who):
			who.weapon_spr.visible = who.held != ""
