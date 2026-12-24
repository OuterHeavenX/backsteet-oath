extends HatMan
## Corporal Binns, THE PASSWORD: he keeps his guard up, and only a finisher from the front opens it. Every so often he goes to the lever
## between the flood gates and calls one: the water shoots across all lanes and carries everybody away, him too if he stands in it, and
## every second time he marches right through it. The lever is there for everybody.

const LEVER := Vector2(965, 224)
const GATES := [Vector2(815, 925), Vector2(1000, 1105)]

var _lever: AfterThing = null
var _water: LaneHazard = null
var _wet := false                    # the water has had him: he stands open as soon as he is up
var _broken := 0
var _row := 0
var _row_t := 0
var _hand_t := 0                     # until then the lever does nothing in Nico's hands
var _offered := false

## What comes out of a gate.
class Water extends Node2D:
	var mark: LaneHazard
	var _t := 0

	func tick() -> void:
		if not is_instance_valid(mark) or mark.over_now:
			mark = null
			HatMan.let_go(self)
			return
		_t += 1
		queue_redraw()

	func _draw() -> void:
		if mark == null or mark.t <= mark.warn:
			return
		var k := clampf((mark.t - mark.warn) / 10.0, 0.0, 1.0) * clampf((mark.warn + mark.active - mark.t) / 16.0, 0.0, 1.0)
		if SpriteLib.has_thing("spout"):
			for i in 6:
				draw_set_transform(Vector2((i - 2.5) * mark.half.x * 0.36, (i % 2) * 6.0), mark.arrow.x * 0.16, Vector2(1.0 if i % 2 else -1.0, k * (0.92 + 0.12 * sin(_t * 0.5 + i))))
				SpriteLib.draw_thing(self, "spout", _t / 4 + i, Vector2.ZERO, Color(1, 1, 1, minf(1.0, k * 2.0)))
			draw_set_transform(Vector2.ZERO)
			return
		for i in 5:
			var x := (i - 2) * mark.half.x * 0.42 + 4.0 * sin(_t * 0.4 + i)
			var h := (58.0 + 12.0 * sin(_t * 0.6 + i * 2.1)) * k
			draw_line(Vector2(x, 0), Vector2(x + mark.arrow.x * 16.0 * k, -h), Color(0.62, 0.86, 0.96, 0.5), 17.0, true)
			draw_line(Vector2(x, 0), Vector2(x + mark.arrow.x * 14.0 * k, -h * 0.9), Color(0.92, 0.98, 1.0, 0.75), 6.0, true)
			draw_circle(Vector2(x + mark.arrow.x * 16.0 * k, -h), 9.0 * k + 1.0, Color(0.94, 0.99, 1.0, 0.6 * k), true, -1.0, true)

func wears() -> String:
	return "cone"

func blows() -> Array:
	return [["nc_baton", 1.0]]

func due() -> int:
	return 560

func start() -> void:
	clock = 240

func dress(r: Node) -> void:
	_lever = AfterThing.put(r, "gate_lever", LEVER, {"size": Vector2(14, 34), "deep": 5.0, "hit": func(_who): pull(-1)})

func tick() -> bool:
	b.counter_pending = 0            # no blow without a warning
	_row_t = maxi(0, _row_t - 1)
	if _row_t == 0:
		_row = 0
	_offer_lever()
	if _wet and fighting() and b.can_act():
		_wet = false
		gape(60)
	return super.tick()

# ---------------------------------------------------------------- the lever
## He calls the gate that Nico is nearer to. On the way there he puts up with a good deal; a blow at the lever breaks it off.
func trick() -> void:
	open = 0
	goal = LEVER + Vector2(18.0 if b.position.x > LEVER.x else -18.0, 12.0)
	pace = speed() * 1.4
	if not await when(func(): return goal == Vector2.INF, 420):
		return
	b.facing = 1 if LEVER.x > b.position.x else -1
	if _broken < 2 and await hold("swing", 45) != "done":
		_broken += 1
		count("broken")
		return
	if _broken >= 2:                 # the third time he has made up his mind
		_broken = 0
		pose = "swing"
		if not await ticks(45):
			return
	var i := 0 if absf(nico().position.x - 870.0) < absf(nico().position.x - 1052.0) else 1
	mid(i)
	if not pull(i) or tricks % 2 == 1:
		return
	# every second time he marches into his own water
	var h := [_water]
	goal = Vector2((GATES[i].x + GATES[i].y) * 0.5, clampf(nico().position.y, 250.0, 320.0))
	pace = 80.0
	await when(func(): return _struck(h[0], 30) or _wet)

## The word is on the button only while the lever can be pulled: not in the seven seconds after he has done it, nor while the water runs.
func _offer_lever() -> void:
	var on: bool = _can_pull() and t >= _hand_t
	if on == _offered or not is_instance_valid(_lever):
		return
	_offered = on
	var id := "thing:%d" % _lever.get_instance_id()
	room.withdraw(id)
	if on:
		room.offer(id, Act4Part.short("hat pull"), Act4Part.short("hat lever"), _lever, pull.bind(-1), Vector2(_lever.half_w + 14.0, 26.0))

func _can_pull() -> bool:
	return fighting() and not (is_instance_valid(_water) and not _water.over_now)

## A gate opens (-1 = the one that is nearer to him). False = the water runs already.
func pull(i: int) -> bool:
	if not _can_pull():
		return false
	var by_hand := i < 0
	if by_hand and t < _hand_t:
		return false
	if by_hand:
		_hand_t = t + 420            # a lever is no machine gun
		i = 0 if b.position.x < LEVER.x else 1
		count("lever")
		kind.speak(nico(), str(kind.row.mid[i]))
	_lever.frame = 1
	Audio.sfx("gate_squeal", -3.0)
	Audio.sfx("alarm", -12.0)
	var g: Vector2 = GATES[i]
	_water = LaneHazard.strip(room, Rect2(g.x, room.walk_top, g.y - g.x, room.walk_bot - room.walk_top), marked({"warn": 90, "active": 120, "look": "water",
		"share": 0.04, "boss_share": 0.07, "kb": 270.0, "launch": 190.0, "arrow": Vector2(-1.0 if i == 0 else 1.0, 0.0), "jump": 0.0, "sfx": "splash",
		"on_catch": _washed}))
	for y in [246.0, 288.0, 328.0]:
		var w := Water.new()
		w.mark = _water
		w.position = Vector2(_water.position.x, y)
		room.add_thing(w)
	count("gate")
	_lever_back(_water)
	return true

func _lever_back(h: LaneHazard) -> void:
	var _me := self
	var it := [h]
	await when(func(): return not is_instance_valid(it[0]) or it[0].over_now)
	if is_instance_valid(_lever):
		_lever.frame = 0

func _washed(a: Actor) -> void:
	if a == b:
		_wet = true
		count("washed")

# ---------------------------------------------------------------- the guard
func hurt(attacker: Actor, d: Dictionary, raw: float) -> float:
	raw = super.hurt(attacker, d, raw)
	if raw <= 0.0 or attacker == null or attacker == room.hazard_actor or open > 0 or d.get("thrown", false):
		return raw
	if marches():
		return raw * 0.5
	if signf(attacker.position.x - b.position.x) != float(b.facing) or not b.state in ["idle", "walk", "guard"]:
		return raw
	_row += 1
	_row_t = 110
	if d.get("guard_break", false) or d.get("knockdown", false) or _row % 3 == 0:
		_row = 0
		open = 60
		open_pose = "dizzy"
		mid(2, true)
		count("opened")
		if b.state == "guard":
			b.set_state("idle")
		return raw
	b.set_state("guard")
	b.guard_t = 99
	b.guard_hold = 34
	count("guarded")
	return raw

## On his way to the lever, or into the water.
func marches() -> bool:
	return trick_on and (goal != Vector2.INF or pose == "swing" and _broken == 0)

## Nobody stops a corporal who marches.
func soften(d: Dictionary) -> Dictionary:
	if not marches() or d.get("unblockable", false):
		return d
	var res := d.duplicate()
	res["knockdown"] = false
	res["hitstun"] = 3
	res["kb"] = 0
	return res

func attack_over(id: String) -> void:
	super.attack_over(id)
	rest += 14

func end() -> void:
	if is_instance_valid(_lever):
		room.withdraw("thing:%d" % _lever.get_instance_id())
		_lever.on_hit = Callable()

## Nico does it badly. He does it perfectly, and then his arm comes down like something that has been up since March.
func act(word: String) -> void:
	kind.hands(true)
	b.scripted_anim = ""
	if not await kind.gesture(word):
		return
	kind.hands(true, "wave")
	Audio.sfx("cloth")
	if not await kind.wait(36):
		return
	b.scripted_anim = "victory"
	Audio.sfx("clack", -6.0)
	if not await kind.wait(60):
		return
	kind.hands(true)
	b.scripted_anim = "talk"
	await kind.wait(50)

func rests() -> String:
	return "talk"
