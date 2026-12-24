extends LinePlatform
## CANAL LOW LEVEL (docs/after_hours/3_line.md 4.4 and 8.2): red means stop. The cabin rings, the lamp turns amber, then red, and on red
## nobody moves: whoever takes a step, strikes or jumps gets a jet of water from below. The inspectors know that and stand like posts, in
## the middle of a blow if need be; people without a ticket learn it. What the water does to him is not held against him, and nothing
## touches somebody who stands still. Every second red a wave runs west along the front of the deck.
## In Miss Reed's fight the same lamp turns faster; her head (boss_signals.gd) asks `color` and listens to `turned` and `judged`.

signal turned(to: String)                 # "green", "amber", "red"
signal judged(still: bool)                # the end of a red: has Nico stood still?

const GRACE := 10                         # the first ticks of a red do not count
const SLACK := 5.0                        # nor do the last units of a step
const LAMPS := ["red", "amber", "green"]
const WAKE := Rect2(0, 290, 0, 38)        # the front lane
const WAKE_WARN := [72, 96]

var color := "green"
var t := 0
var reds := 0
var moved := 0.0
var guilty := false
var half := false                         # Miss Reed has lost half her health: shorter greens, a wave with every red
var lamp: Lamp = null
var crowd: LineManners.Crowd = null
var _wake: LaneHazard = null
var _sinners: Dictionary = {}             # somebody without a ticket -> where he stood when it turned red
var _held: Array = []

func boss_fight() -> bool:
	return kind in ["guardian", "guard"]

## How long a color lasts, in ticks.
func length(c: String) -> int:
	if not boss_fight():
		var amber := int(line.num("canal_red", "amber", 60.0))
		var red := int(line.num("canal_red", "red", 80.0))
		return red if c == "red" else amber if c == "amber" else int(line.num("canal_red", "every", 720.0)) - amber - red
	if c == "green":
		var v: Array = line.own().get("num", {}).get("reed", {}).get("green", [360, 250])      # not a pair of difficulties: before and below half
		return int(v[1 if half else 0])
	return int(line.num("reed", c, 60.0))

func rule_on() -> void:
	reds = 0
	t = 0 if boss_fight() else length("green") / 3          # the first red comes early: one has to see it once
	lamp = Lamp.new()
	Story.world.hud.add_child(lamp)
	_show("green")

func rule_off() -> void:
	_let_go()
	_stop_wake()
	if lamp != null and is_instance_valid(lamp):
		lamp.queue_free()
	lamp = null
	if room != null and room.vis != null:
		for c in LAMPS:
			room.vis.show_state("signal_" + c, false)
			room.vis.show_state("rope_" + c, false)
		_ripples(true)
	color = "green"

func _show(c: String) -> void:
	color = c
	if room.vis != null:
		for x in LAMPS:
			room.vis.show_state("signal_" + x, x == c)
			room.vis.show_state("rope_" + x, x == c)
	if lamp != null:
		lamp.color = c
	turned.emit(c)

func _ripples(on: bool) -> void:
	if room.vis == null or room.vis.life == null:
		return
	for x in ["net_a", "net_b", "net_c", "net_d", "net_car_a", "net_car_b"]:
		room.vis.life.play(x, "flow" if on else "still")

func rule_tick() -> void:
	var nobody := standing().is_empty() and not boss_fight()
	if nobody or not boss_fight() and line.watch.fallen() and color != "red":
		if color != "green":
			_let_go()
			_ripples(true)
			_show("green")
		if nobody:
			t = 0
		return
	if boss_fight() and color == "green" and line.watch.fallen():
		return
	t += 1
	if lamp != null:
		lamp.part = float(t) / maxf(1.0, length(color))
	match color:
		"green":
			# a wave is announced a little before the bell, so that it has its full warning and runs when the lamp is red
			if t == length("green") - maxi(0, _wake_warn() - length("amber")) and (half or reds % 2 == 1):
				_send_wake()
			if t >= length("green"):
				t = 0
				Audio.sfx("desk_bell", 0.0, 0.0)
				_show("amber")
		"amber":
			if t % 30 == 0:
				Audio.sfx("clack", -7.0, 0.0)
			if t >= length("amber"):
				_turn_red()
		"red":
			_on_red()
			if t >= length("red"):
				_turn_green()

func _turn_red() -> void:
	t = 0
	reds += 1
	moved = 0.0
	guilty = false
	_sinners = {}
	for e in standing():
		if e.gang != "insp" and not e is Boss and randf() < 0.5:
			_sinners[e] = e.position
	for pr in room.projectiles.duplicate():                 # nothing flies on red
		if pr.team == Actor.TEAM_ENEMY:
			pr._break() if pr.kind == "break" else pr.finish()
	Audio.sfx("lamp_on", -1.0, 0.0)
	Audio.sfx("tell_unblock", -5.0, 0.0)
	_ripples(false)
	_show("red")
	_shield()

## Whoever stands still is safe from everybody, from the first tick on: a blow that was on its way when the lamp turned does not land.
func _shield() -> void:
	nico.invuln = maxi(nico.invuln, 2)
	nico.body.modulate.a = 1.0

func _on_red() -> void:
	_freeze()
	if t <= GRACE:
		if not line.watch.fallen():
			_shield()
		return
	var p := nico
	if not guilty and not line.watch.fallen():
		if p.state in ["walk", "run", "carry"]:
			moved += p.vel.length() / 60.0
		var struck: bool = p.state == "attack" and p.atk_t <= t - GRACE
		if moved > SLACK or struck or p.state == "jump" and p.state_t <= t - GRACE:
			guilty = true
			if lamp != null:
				lamp.shout = 30
			jet(p)
		else:
			_shield()
	for e in _sinners.keys():
		if not is_instance_valid(e) or e.dead:
			_sinners.erase(e)
		elif e.is_hittable() and e.position.distance_to(_sinners[e]) > SLACK + 8.0:
			_sinners.erase(e)
			jet(e)

func _turn_green() -> void:
	t = 0
	_let_go()
	_ripples(true)
	Audio.sfx("lamp_off", -3.0, 0.0)
	var still: bool = not guilty and not line.watch.fallen()
	_show("green")
	judged.emit(still)

## They stand as they are. Whoever is in the air comes down first.
func _freeze() -> void:
	for a in room.actors:
		if not is_instance_valid(a) or not a is Enemy or a.dead or a.frozen or _sinners.has(a) or a.is_airborne() or a.state in ["knockdown", "getup", "thrown", "carried"] or a is Boss:
			continue
		a.vel = Vector2.ZERO
		a.frozen = true
		a.set_meta("scripted_freeze", true)
		_held.append(a)

func _let_go() -> void:
	for a in _held:
		if is_instance_valid(a):
			a.set_meta("scripted_freeze", false)
			a.frozen = false
	_held = []

## Water from below: it lifts him off his feet.
func jet(a: Actor) -> void:
	var group := "reed" if boss_fight() else "canal_red"
	a.invuln = 0
	var s := Spout.new()
	s.position = a.position + Vector2(0, 2)
	room.add_thing(s)
	Audio.sfx("splash", 1.0, 0.05)
	var d := {"power": 0.0, "kb": 20.0, "launch": 300.0, "knockdown": true, "unblockable": true, "hitstun": 30, "sfx": "splash", "fx": "splash", "hitstop": 5, "shake": 2}
	a.receive_hit(room.hazard_actor, d, a.max_hp * line.num(group, "share", 0.07) / a.defense_factor(), 1 if a.facing < 0 else -1)

func _wake_warn() -> int:
	return int(round(LaneHazard.warning(WAKE_WARN) * room.warn_mult))

func _send_wake() -> void:
	_stop_wake()
	var s := span()
	var push := 100.0 if boss_fight() else 90.0
	_wake = LaneHazard.strip(room, Rect2(s.x, WAKE.position.y, s.y - s.x, WAKE.size.y), {"warn": WAKE_WARN, "act": "push", "push": Vector2(-push, 0), "over": 50, "active": 50,
			"look": "water", "arrow": Vector2(-1, 0), "jump": 0.0, "sfx": "splash", "warn_sfx": "fountain_cough"})

func _stop_wake() -> void:
	if _wake != null and is_instance_valid(_wake):
		_wake.cancel()
	_wake = null

func work(e: Enemy, _i: int) -> void:
	e.facing = 1
	e.scripted_anim = {"brawler": "wipe", "flanker": "look_up", "blocker": "stand", "weapon": "stand", "thrower": "watch", "heavy": "stand"}.get(e.arche_id, "stand")

## Nobody fights. Somebody watches the window of the fish, somebody counts bicycles, somebody sleeps.
func quiet() -> bool:
	crowd = LineManners.Crowd.put(room, [
		{"sprite": "insp_weapon", "at": Vector2(1392, 246), "face": -1, "pose": "stand", "greet": "salute", "hear": [[0, "Stand still for the lamp."], [0, "I've stopped trains with this. I would have."]]},
		{"sprite": "insp_brawler", "at": Vector2(1262, 314), "face": 1, "pose": "wipe", "greet": "cap_off", "hear": [[1, "Nothing personal, young man. It's in the booklet."]]},
		{"sprite": "insp_flanker", "at": Vector2(1092, 244), "face": -1, "pose": "look_up", "hear": [[2, "Sign here. And here. And here."]]},
		{"thing": ["sleeper_caps", {"size": Vector2(50, 46)}], "at": Vector2(972, 244)},
		{"sprite": "insp_thrower", "at": Vector2(926, 252), "face": 1, "pose": "stand", "greet": "attention", "hear": [[4, "(Not so loud. That one's got the early shift.)"]]},
		{"sprite": "insp_brawler", "at": Vector2(806, 282), "face": 1, "pose": "watch", "hear": [[5, "That's a wedding watch."], [6, "It was a good wedding."]]},
		{"sprite": "insp_weapon", "at": Vector2(838, 282), "face": -1, "pose": "watch"},
		{"sprite": "insp_blocker", "at": Vector2(684, 252), "face": 1, "pose": "guard", "greet": "salute", "hear": [[7, "Mind the gap."]]},
		{"thing": ["mop", {"size": Vector2(11, 52)}], "at": Vector2(1276, 316)}])
	return await super.quiet()

func clear() -> void:
	super.clear()
	if crowd != null and is_instance_valid(crowd):
		crowd.away()
	crowd = null

## The jet: up, and down again.
class Spout extends Node2D:
	const LIFE := 34
	var age := 0

	func tick() -> void:
		age += 1
		queue_redraw()
		if age > LIFE:
			Story.world.room.remove_thing(self)

	func _draw() -> void:
		var k := sin(PI * clampf(float(age) / LIFE, 0.0, 1.0))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, maxf(0.05, k)))
		if not SpriteLib.draw_thing(self, "spout", age / 4, Vector2.ZERO, Color(1, 1, 1, minf(1.0, k * 2.5))):
			draw_rect(Rect2(-7, -76, 14, 76), Color(0.8, 0.97, 1.0, 0.7 * k))

## The signal at the top of the screen: three glasses, one of them lit; red is the largest and says STOP by its shape as well.
class Lamp extends Control:
	const COLS := {"red": Color(1.0, 0.25, 0.18), "amber": Color(1.0, 0.70, 0.18), "green": Color(0.30, 0.92, 0.52)}
	var color := "green"
	var part := 0.0
	var shout := 0
	var n := 0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_d: float) -> void:
		n += 1
		shout = maxi(0, shout - 1)
		visible = not get_tree().paused
		position = Vector2(get_viewport_rect().size.x * 0.5, 0)
		queue_redraw()

	func _draw() -> void:
		var at := Vector2(0, 34)
		var c: Color = COLS[color]
		var big := 14.0 if color != "green" else 9.0
		var lit := color != "amber" or (n / 15) % 2 == 0 or Settings.flash < 0.5
		draw_circle(at, big + 4.0, Color(0.08, 0.06, 0.11, 0.86), true, -1.0, true)
		if color != "green":
			draw_circle(at, big + 9.0 + (4.0 if shout > 0 else 0.0), Color(c, 0.22), true, -1.0, true)
		draw_circle(at, big, c if lit else c.darkened(0.65), true, -1.0, true)
		draw_arc(at, big + 4.0, -PI * 0.5, -PI * 0.5 + TAU * clampf(1.0 - part, 0.0, 1.0), 40, Color(c.lightened(0.3), 0.95), 2.2, true)
		if color == "red":                      # a hand's breadth of white: no way through
			draw_rect(Rect2(at + Vector2(-9.0, -2.6), Vector2(18.0, 5.2)), Color(1, 0.97, 0.9))
