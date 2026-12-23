extends HatMan
## Reggie Strand, TWICE REMOVED: each of his blows comes a second time, in the same lane, and after the second he bows and is open. At two
## fifths of his health he goes over the rail. He comes back up the beach stairs, wet, with a lobster on his hat and the striker's mallet,
## and where he drips people slide. Then he goes over the rail again.

const STAIRS := Vector2(300, 224)
const SECOND := {"nc_slap": "nc_slap2", "nc_run": "nc_run2", "nc_mallet": "nc_mallet2"}
const LAST := 0.4                    # so much of his health is the second act

var acts := 1
var away := false
var removed := 0
var _twice := ""                     # the same blow again
var _drip := 0
var _pair: Array = []                # the two rings of the mallet
var _slides: Array = []              # [actor, ticks, side]
var _hands: Hands = null

## Where he has dripped.
class Puddle extends Node2D:
	var life := 900

	func _ready() -> void:
		z_index = -7

	func tick() -> void:
		life -= 1
		modulate.a = clampf(life / 60.0, 0.0, 1.0)
		if life <= 0:
			HatMan.let_go(self)

	func _draw() -> void:
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.34))
		draw_circle(Vector2.ZERO, 21.0, Color(0.45, 0.68, 0.86, 0.42), true, -1.0, true)
		draw_circle(Vector2(-5, -5), 8.0, Color(0.90, 0.97, 1.0, 0.40), true, -1.0, true)

## Two hands on the rail; with every pull more of him.
class Hands extends Node2D:
	var shake := 0

	func tick() -> void:
		shake = maxi(0, shake - 1)
		queue_redraw()

	func _draw() -> void:
		var y := -(shake % 3)
		for x in [-9.0, 9.0]:
			draw_circle(Vector2(x, y), 4.6, Color("1a1226"), true, -1.0, true)
			draw_circle(Vector2(x, y), 3.6, Color("f0c8a0"), true, -1.0, true)
			draw_line(Vector2(x, y + 4.0), Vector2(x, 9.0), Color("bfe0f0"), 5.0, true)

## It walks off by itself.
class Lobster extends Node2D:
	var way := 1.0
	var _t := 0

	func tick() -> void:
		_t += 1
		position.x += way * 0.45
		queue_redraw()

	func _draw() -> void:
		var red := Color("d8402c")
		var hop := absf(sin(_t * 0.3)) * 1.5
		for i in 3:
			draw_line(Vector2(-4 + i * 4, -3), Vector2(-6 + i * 5 + sin(_t * 0.4 + i) * 2.0, 0), red.darkened(0.3), 1.4, true)
		draw_set_transform(Vector2(0, -5.0 - hop), 0.0, Vector2(1.0, 0.55))
		draw_circle(Vector2.ZERO, 8.5, Color("1a1226"), true, -1.0, true)
		draw_circle(Vector2.ZERO, 7.5, red, true, -1.0, true)
		draw_set_transform(Vector2.ZERO)
		for s in [-1.0, 1.0]:
			draw_circle(Vector2(way * 11.0, -8.0 - hop + s * 3.0), 2.8, red.lightened(0.15), true, -1.0, true)

func wears() -> String:
	return "tophat"

func blows() -> Array:
	return [["nc_slap", 1.2], ["nc_run", 1.0]] if acts == 1 else [["nc_mallet", 1.0]]

func due() -> int:
	return 1 << 30

func counts() -> String:
	return Act4Part.short("hat removed").split("|")[removed - 1] if removed > 0 else ""

func tick() -> bool:
	if fighting():
		_slide()
	if away:
		b.vel = Vector2.ZERO
		return false
	var res := super.tick()
	if acts == 1 and fighting():
		b.min_hp = maxi(2, int(b.max_hp * LAST))
	return res

func each() -> bool:
	if _twice != "":
		var id := _twice
		_twice = ""
		strike(id)
		return true
	if acts == 2:
		_drip -= 1
		if _drip <= 0:
			_drip = 170
			var p := Puddle.new()
			p.position = b.position
			room.add_thing(p)
			Audio.sfx("splash", -20.0, 0.1, 1.8)
	return false

func attack_over(id: String) -> void:
	if SECOND.has(id):
		_twice = SECOND[id]
		if tricks == 0:
			tricks = 1
			mid(0)
		return
	super.attack_over(id)
	count("twice")
	gape(60, "bow")

func strike(id: String) -> void:
	super.strike(id)
	if id == "nc_mallet":
		var at: Vector2 = room.clamp_ground(b.position + Vector2(b.facing * 34.0, 0.0))
		_pair.clear()
		for w in [60, 84]:
			_pair.append(LaneHazard.ring(room, at, Vector2(40, 14), marked({"warn": w, "share": 0.035, "skip": [b], "sfx": "slam"})))
		_only_twice(_pair.duplicate())

func _only_twice(rings: Array) -> void:
	var _me := self
	var was := hits
	await when(func(): return hits != was or not is_instance_valid(rings[1]))
	for h in rings:
		if is_instance_valid(h) and h.t < h.warn:
			h.cancel()

func was_hit(attacker: Actor, d: Dictionary) -> void:
	_twice = ""
	if acts == 1 and b.hp <= b.min_hp and fighting() and not away:
		hits += 1
		_interval()
		return
	super.was_hit(attacker, d)

# ---------------------------------------------------------------- over the rail
## The end of the first act, 240 ticks of nothing, and the second.
func _interval() -> void:
	var _me := self
	away = true
	acts = 2
	b.team = Actor.TEAM_NEUTRAL
	mid(1)
	await _over()
	if not fighting():
		return
	removed = 1
	count("removed")
	room.big_word(counts(), Vector2(room.cam_x, 150), 1.4)
	if not await ticks(240):
		return
	b.position = STAIRS
	room.set_arena(STAIRS.x - 60.0, room.arena.y)
	b.wear_hat("lobster")
	b.equip_weapon("mallet", 9999)
	_show()
	b.team = Actor.TEAM_ENEMY
	Audio.sfx("splash", -4.0)
	room.spawn_fx("splash", STAIRS, 4.0)
	away = false
	rest = 60
	_drip = 0
	await ticks(50)
	if fighting():
		mid(2)

func _show() -> void:
	RenderingServer.canvas_item_set_custom_rect(b.get_canvas_item(), false)
	RenderingServer.canvas_item_set_clip(b.get_canvas_item(), false)
	b.visible = true
	b.no_shadow = false
	b.z = 0.0
	b.vz = 0.0
	b.set_state("idle")
	b.scripted_anim = ""

func _one_tick(k: CallHat) -> bool:
	await k.get_tree().physics_frame
	while k.alive() and b.get_tree().paused:
		await b.get_tree().physics_frame
	return k.alive() and is_instance_valid(b)

## A few steps to the rail, over it, and down behind it: his picture ends at the rim (as in Story._over_the_rail).
func _over() -> void:
	var k := kind
	var side := 1.0 if b.position.x >= nico().position.x else -1.0
	if b.position.x + side * 100.0 < 60.0 or b.position.x + side * 100.0 > room.width - 60.0:
		side = -side
	var from: Vector2 = Vector2(b.position.x + side * 34.0, room.walk_top + 1.0)
	b.set_state("idle")
	b.lying = false
	b.facing = int(side)
	b.scripted_anim = "run"
	Audio.sfx("whoosh", -6.0)
	var start_at := b.position
	var n := maxi(8, int(start_at.distance_to(from) / 5.0))
	for i in n:
		if not await _one_tick(k):
			return
		b.position = start_at.lerp(from, (i + 1.0) / n)
		b.z = 0.0
	b.scripted_anim = "jump"
	b.no_shadow = true
	Audio.sfx("jump", -4.0)
	var rim := from.y - 16.0
	for i in 37:
		if not await _one_tick(k):
			return
		var f := i / 36.0
		b.position = from + Vector2(side * 54.0 * f, (rim - 4.0 - from.y) * f)
		b.z = maxf(0.0, 230.0 * f - 292.0 * f * f)
		b.vz = 0.0
		if f > 0.4:
			RenderingServer.canvas_item_set_custom_rect(b.get_canvas_item(), true, Rect2(-90, -300, 180, 300.0 + rim - b.position.y))
			RenderingServer.canvas_item_set_clip(b.get_canvas_item(), true)
	b.visible = false
	b.z = 0.0
	Audio.sfx("splash")
	room.shake(2)

# ---------------------------------------------------------------- wet boards
## Whoever runs over one slides on.
func _slide() -> void:
	for s in _slides:
		if is_instance_valid(s[0]) and not s[0].dead:
			s[0].position = room.move_actor(s[0], Vector2(s[2] * 2.6, 0.0))
		s[1] -= 1
	_slides = _slides.filter(func(s): return s[1] > 0)
	for p in room.things:
		if not is_instance_valid(p) or not p is Puddle:
			continue
		for a in room.actors:
			if a == b or a.is_airborne() or absf(a.position.x - p.position.x) > 20.0 or absf(a.position.y - p.position.y) > 7.0:
				continue
			if not (a.state == "run" or absf(a.vel.x) > 95.0) or _slides.any(func(s): return s[0] == a):
				continue
			_slides.append([a, 20, signf(a.vel.x) if a.vel.x != 0.0 else float(a.facing)])
			Audio.sfx("whoosh", -10.0)
			room.spawn_fx("splash", a.position, 0.0)
			count("slid")

func topples() -> bool:
	return false

func end() -> void:
	_slides.clear()
	if not out and b != null and is_instance_valid(b):
		_show()

func rests() -> String:
	return "beaten"

## The second time over the rail. Two hands come up on it.
func sit() -> void:
	seated = false
	await _over()
	var k := kind
	if k == null or not k.alive():
		return
	removed = 2
	k.calls.world.hud.set_timer(counts())
	room.focus_camera(clampf(b.position.x, 60.0, room.width - 60.0))
	room.big_word(counts(), Vector2(room.cam_x, 150), 1.2)
	b.position = Vector2(clampf(b.position.x, 60.0, room.width - 60.0), room.walk_top + 1.0)
	_hands = Hands.new()
	_hands.position = Vector2(b.position.x, room.walk_top - 15.0)
	room.add_thing(_hands)
	_bring(k, nico(), Vector2(b.position.x, room.walk_top + 8.0), b.position.x + 4.0)
	await k.until(func(): return with_him, 200)
	if not k.alive():
		return
	if k.again:
		_up()
	seated = true

func _up() -> void:
	if is_instance_valid(_hands):
		room.remove_thing(_hands)
	b.position = room.clamp_ground(Vector2(b.position.x + 30.0, room.walk_top + 12.0))
	_show()
	b.scripted_anim = "beaten"
	b.facing = -1
	room.spawn_fx("splash", b.position, 0.0)
	Audio.sfx("fall", -4.0)

## Three pulls, and a wet cousin lies on the planks. The lobster has had enough.
func act(word: String) -> void:
	var tug := func(i: int):
		Audio.sfx("cloth", 0.0, 0.1)
		if is_instance_valid(_hands):
			_hands.shake = 14
			_hands.position.y -= 3.0
		nico().calm["pose"] = "slump" if i % 2 == 0 else "offer"
		if i == 2:
			_up()
	kind.hands(true, "offer")
	if not await kind.gesture(word, nico().position, 3, tug, 20):
		return
	kind.hands(true)
	var l := Lobster.new()
	l.position = b.position + Vector2(20.0, 8.0)
	room.add_thing(l)
	Audio.sfx("clack", -8.0)
	if not await kind.wait(50):
		return
	var n: NPC = kind.calls.person(room, "birdie", room.clamp_ground(b.position + Vector2(64.0, 4.0)), {"facing": -1})
	n.modulate.a = 0.0
	n.create_tween().tween_property(n, "modulate:a", 1.0, 0.3)
	await kind.wait(24)
