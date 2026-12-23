extends HatMan
## Elmer, NINE CANDLES: he has taken every bulb of the station, and it is dark but for his hat. With every eighth of his health a candle goes
## out and the light gets smaller. He never leaves it: in the dark Nico is safe from him, and his men only hear him when he is close. From
## five candles on he counts aloud. At one the fight is over: he holds both hands around it.

const LIGHT := Color(1.0, 0.80, 0.46)
const HEARS := 60.0

var candles := 9
var _flames: Array = []              # Sprite2D on the hat, one for each wick that burns
var _glow := {}
var _dark := 0                       # ticks Nico has stood in the dark
var _bright := 1.0
var _heap: AfterThing = null

func wears() -> String:
	return "candles"

func blows() -> Array:
	return [["nc_shovel", 1.5], ["nc_ground", 1.0]]

func due() -> int:
	return 1 << 30

func dress(r: Node) -> void:
	_bright = r.vis._dark_target
	Night.level(r, 0.25, 0.01)
	r.vis.add_follow_light(b, reach(), LIGHT, 0.62, Vector2(0, -8), true)
	if not r.vis.glows.is_empty() and r.vis.glows[-1].get("follow") == b:
		_glow = r.vis.glows[-1]
		_glow["scale"] = _glow.spr.scale / reach()
	_heap = AfterThing.put(r, "bulb_heap", r.clamp_ground(b.position + Vector2(70, -36)))
	r.token_gate = func(e): return -1 if not fighting() or in_light() or _dark > 600 or e.position.distance_to(r.player.position) < HEARS else 0
	_light_up()

func _light_up() -> void:
	if b._hats.is_empty():
		return
	var all = SpriteLib._read_json(SpriteLib.HAT_DIR + "hats.json")
	for w in all.get("wicks", []):
		var s := Sprite2D.new()
		s.texture = SpriteLib.tex(SpriteLib.HAT_DIR + "candle_flame_0.png")
		s.centered = false
		s.offset = Vector2(float(all.candle_flame_0[0]), float(all.candle_flame_0[1]))
		s.position = Vector2(float(w[0]), float(w[1]))
		b._hats[0].add_child(s)
		_flames.append(s)

func reach() -> float:
	return kind.n("ul_light", 230.0) - (9 - candles) * kind.n("ul_less", 25.0)

func in_light() -> bool:
	return b.position.distance_to(nico().position) < reach()

func tick() -> bool:
	for i in _flames.size():
		if is_instance_valid(_flames[i]) and (t + i * 3) % 7 == 0:
			_flames[i].texture = SpriteLib.tex(SpriteLib.HAT_DIR + "candle_flame_%d.png" % ((t / 7 + i) % 3))
	if fighting():
		_dark = 0 if in_light() else _dark + 1
	return super.tick()

func may() -> bool:
	return in_light()

func speed() -> float:
	return b.ai_speed * (1.35 if candles <= 5 else 1.0)

## Out of his light he does not go.
func each() -> bool:
	if in_light():
		return false
	halt("")
	face(nico().position.x - b.position.x)
	return true

func strike(id: String) -> void:
	super.strike(id)
	if id == "nc_ground":
		_only_if_it_comes(LaneHazard.ring(room, b.position, Vector2(50, 18), marked({"warn": 60, "share": 0.07, "skip": [b], "sfx": "slam"})))

func attack_over(id: String) -> void:
	super.attack_over(id)
	if candles <= 5:
		rest = mini(rest, 40)
		var words := Act4Part.short("hat numbers").split("|")
		kind.speak(b, words[clampi(candles, 1, words.size()) - 1])

func was_hit(attacker: Actor, d: Dictionary) -> void:
	while candles > 1 + int(ceil(frac() * 8.0 - 0.001)) or candles > 1 and b.hp <= 1:
		_out()
	super.was_hit(attacker, d)

func _out() -> void:
	candles -= 1
	if not _flames.is_empty():
		var s: Sprite2D = _flames.pop_at(randi() % _flames.size())
		s.queue_free()
	room.spawn_fx("smoke", b.position, 58.0)
	Audio.sfx("whiff", -4.0)
	count("candle")
	if not _glow.is_empty() and is_instance_valid(_glow.spr):
		_glow.r = reach()
		_glow.spr.scale = _glow.scale * reach()
	if candles in [7, 5, 2]:
		mid([7, 5, 2].find(candles))

func counts() -> String:
	return Act4Part.short("hat candles", candles)

func flies() -> bool:
	return false

func topples() -> bool:
	return false

func rests() -> String:
	return "one_knee"

## He is down on one knee where he stands, and nobody touches the last one.
func end() -> void:
	room.token_gate = Callable()
	if out:
		b.set_state("idle")
		b.z = 0.0
		b.vz = 0.0
		b.scripted_anim = "one_knee"

func curb() -> Vector2:
	return b.position

## Three quarter turns, and it hums. Then the two of them sit there for a while.
func act(word: String) -> void:
	var at := beside(b.position)
	var turn := func(i: int):
		Audio.sfx("creak" if i < 2 else "lamp_on", -3.0)
		if i == 2:
			Night.level(room, maxf(_bright, 0.86), 0.5)
			room.vis.add_follow_light(b, 90.0, LIGHT, 0.6, Vector2(-b.facing * 14.0, -84.0))
	kind.hands(true, "point_up")
	if not await kind.gesture(word, at, 3, turn, 22):
		return
	if not await kind.wait(40):
		return
	b.scripted_anim = "talk"
	kind.throw_hat()
	if not await kind.wait(50):
		return
	kind.hands(true, "beaten")
	b.scripted_anim = "beaten"
	b.facing = nico().facing
	await kind.wait(90)
