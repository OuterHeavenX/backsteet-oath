class_name HatMan
extends Act4Boss
## The head of a man in a hat (docs/after_hours/1_calls.md 9): one idea that lives in his hat, and at most two blows of his own. A man is a
## script res://scripts/after/hat_<xx>.gd with `extends HatMan`; call_hat.gd puts him into the street, sends his men and plays the end. His
## body is the ordinary Boss, but he walks and strikes by himself (stalk), so that no blow comes without its warning.
##
## A man overrides what he needs of:
##   func wears() -> String          the hat he comes with
##   func blows() -> Array           [[row of the table attacks, weight], ..]
##   func due() -> int               ticks until his trick; trick() plays it, may wait with ticks(), when(), and returns when it is over
##   func each() -> bool             every tick he is free to act; true = he has done something else than walk and strike
##   func act(word) -> void          the gesture at the end, tick by tick, see kind.gesture()
##   func end() -> void              the fight is over, or the call is: what he has put into the street goes
##
## All clocks count ticks of the fight (t): they stand still in a pause, in a scene and in the moment of a hard blow.

const OPEN := 1.5                    # what a blow is worth while he stands open

var out := false                     # he has been beaten
var open := 0                        # ticks he stands open
var open_pose := "dizzy"
var rest := 50                       # ticks until his next blow
var next := ""                       # the blow he walks up for
var trick_on := false
var tricks := 0
var clock := 0                       # ticks until his trick is due
var hits := 0                        # blows that have landed on him
var pose := ""                       # what he does while his trick runs ..
var goal := Vector2.INF              # .. or where he goes
var pace := 70.0
var log := {}                        # for the tests: what has happened how often
var seated := false                  # he sits on the curb, and Nico stands by him
var with_him := false
var _near := INF
var _stuck := 0
var _lane := 0
var _said := {}

var kind: CallHat:
	get: return After.parts.calls.kind as CallHat

# ---------------------------------------------------------------- to be overridden
func wears() -> String:
	return ""

func blows() -> Array:
	return []

func due() -> int:
	return 600

func trick() -> void:
	pass

func each() -> bool:
	return false

func act(word: String) -> void:
	await kind.gesture(word)

func end() -> void:
	pass

## What belongs to him is put into the street, before anybody sees it.
func dress(_r: Node) -> void:
	pass

## Does the hat fly off with the last blow? Three of them keep it on until the gesture.
func flies() -> bool:
	return true

## Does the last blow throw him down?
func topples() -> bool:
	return true

## Shares of his health at which he stops until his trick has been seen once more, as the guests in the tent do.
func marks() -> Array:
	return []

## What stands at the top of the screen while he fights.
func counts() -> String:
	return ""

## May he strike now?
func may() -> bool:
	return true

# ---------------------------------------------------------------- the common part
func setup() -> void:
	b.min_hp = 1
	b.guard_chance = 0.0
	b.leash = true

## The fight begins: Nico stands before him.
func start() -> void:
	clock = int(due() * 0.5)

func tick() -> bool:
	if not fighting():
		b.vel = b.vel.move_toward(Vector2.ZERO, 600 * Actor.DT)
		return false
	b.min_hp = maxi(1, int(b.max_hp * float(marks()[tricks]))) if tricks < marks().size() else 1
	if b.hp <= b.min_hp and b.min_hp > 1:
		clock = mini(clock, 30)
	if open > 0:
		open -= 1
	if not trick_on and clock > 0:
		clock -= 1
	if not b.can_act():
		return true
	b.target = nico()
	if open > 0:
		halt(open_pose)
	elif trick_on:
		if goal != Vector2.INF:
			b.scripted_anim = ""
			if go(goal, pace):
				goal = Vector2.INF
		else:
			halt(pose)
	elif clock <= 0 and nico().state != "down":
		_play()
	elif not each():
		stalk()
	return false

func _play() -> void:
	var _me := self                  # a man who still waits is not thrown away with his body
	trick_on = true
	tricks += 1
	next = ""
	pose = ""
	goal = Vector2.INF
	await trick()
	if b == null or not is_instance_valid(b):
		return
	pose = ""
	goal = Vector2.INF
	trick_on = false
	clock = due()
	rest = maxi(rest, 30)

func hurt(_attacker: Actor, _d: Dictionary, raw: float) -> float:
	if out:
		return -1.0
	return raw * (OPEN if open > 0 else 1.0)

func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	hits += 1
	if b.hp <= 1 and fighting():
		out = true
		kind.fell()

func attack_over(_id: String) -> void:
	rest = maxi(rest, randi_range(60, 95))

# ---------------------------------------------------------------- walking and striking
## He walks up to Nico and strikes with one of his blows as soon as it reaches.
func stalk() -> void:
	var p := nico()
	var d := p.position - b.position
	rest = maxi(0, rest - 1)
	b.scripted_anim = ""
	if next == "":
		next = _choose()
	var a: Dictionary = Content.attack(next)
	var reach := float(a.get("reach", float(a.get("x", [0, 30])[1]) - 4.0))
	if p.state == "down" or p.lying or not may():
		if absf(d.x) < 64.0:
			halt("")
			face(d.x)
		else:
			go(Vector2(p.position.x - signf(d.x) * 60.0, p.position.y), speed() * 0.6)
		return
	if absf(d.x) <= reach and absf(d.y) <= float(a.get("depth", 8)) - 1.0:
		halt("")
		face(d.x)
		if rest <= 0 and next != "":
			var id := next
			next = ""
			strike(id)
	elif rest > 24 and absf(d.x) < 60.0:
		halt("")
		face(d.x)
	else:
		go(Vector2(p.position.x - (signf(d.x) if d.x != 0.0 else 1.0) * reach * 0.8, p.position.y), speed())

func speed() -> float:
	return b.ai_speed

func strike(id: String) -> void:
	b.scripted_anim = ""
	b._launch_attack(id)
	count(id)

func _choose() -> String:
	var all := 0.0
	for r in blows():
		all += float(r[1])
	var k := randf() * all
	for r in blows():
		k -= float(r[1])
		if k <= 0.0:
			return str(r[0])
	return ""

## Stands still, in a pose if his sheet has it.
func halt(anim: String) -> void:
	b.vel = b.vel.move_toward(Vector2.ZERO, 900 * Actor.DT)
	b.scripted_anim = anim if anim != "" and b.has_pose(anim) else ""

func face(dx: float) -> void:
	if absf(dx) > 2.0:
		b.facing = 1 if dx > 0.0 else -1

## One step towards `to`, round whatever stands in the way. True = he is there.
func go(to: Vector2, v: float) -> bool:
	to = room.clamp_ground(to)
	var far := b.position.distance_to(to)
	if far < 5.0:
		_near = INF
		b.vel = b.vel.move_toward(Vector2.ZERO, 900 * Actor.DT)
		return true
	_stuck = 0 if far < _near - 0.2 or far > _near + 30.0 else _stuck + 1
	_near = far if _stuck == 0 else _near
	if _stuck > 30:
		_stuck = 0
		_near = INF
		_lane = 40 if b.position.y < (room.walk_top + room.walk_bot) * 0.5 else -40
	b.intent = "approach"
	if _lane != 0:
		b._move_toward(b.position + Vector2(signf(to.x - b.position.x) * 14.0, signf(_lane) * 40.0), v)
		_lane = move_toward(_lane, 0, 1)
		return false
	b._move_toward(to, v)
	return false

# ---------------------------------------------------------------- time
func fighting() -> bool:
	return not out and b != null and is_instance_valid(b) and b.is_inside_tree() and kind != null and kind.on

## Waits so many ticks of the fight. False = it is over: leave at once.
func ticks(n: int) -> bool:
	var to := t + n
	return await when(func(): return t >= to)

## Waits until something holds, at most `limit` ticks (0 = for ever). False = the fight is over, or it took too long.
func when(cond: Callable, limit: int = 0) -> bool:
	var from := t
	while fighting():
		if cond.call():
			return true
		if limit > 0 and t - from >= limit:
			return false
		await b.get_tree().physics_frame
	return false

## Holds a pose for so many ticks: "done", "hit" (a blow has thrown him out of it) or "" (the fight is over).
func hold(anim: String, n: int) -> String:
	pose = anim
	var was := hits
	var to := t + n
	if not await when(func(): return hits != was or t >= to):
		return ""
	pose = ""
	return "hit" if hits != was else "done"

## The ring of a blow that comes down: stopped in the air, it leaves no mark.
func _only_if_it_comes(h: LaneHazard) -> void:
	var _me := self
	var ring := [h]                  # a list: a lambda must not hold what may be gone
	await when(func(): return _struck(ring[0]) or b.state != "attack")
	if is_instance_valid(h) and h.t < h.warn:
		h.cancel()

## The warning of this mark is over, or the mark is gone.
func _struck(h, more: int = 0) -> bool:
	return not is_instance_valid(h) or h.t >= h.warn + more

# ---------------------------------------------------------------- small things
## The words of the row's "mid".
func mid(i: int, once: bool = false) -> void:
	if once and _said.has(i):
		return
	_said[i] = true
	var rows: Array = kind.row.get("mid", [])
	if i < rows.size():
		kind.speak(b, str(rows[i]))

func count(id: String) -> void:
	log[id] = int(log.get(id, 0)) + 1

## He stands open: whatever reaches him counts one and a half times.
func gape(n: int, anim: String = "dizzy") -> void:
	open = maxi(open, n)
	open_pose = anim
	if anim == "dizzy":
		room.spawn_fx("stars", Vector2(0, -b.height - 4.0), 0.0, b, n)

## A ring or a strip that hurts nobody but the ones it should: the warning is that of the call (CallKind.warn).
func marked(o: Dictionary) -> Dictionary:
	var w := kind.warn(o.get("warn", 70))
	o["warn"] = [w, w]
	return o

## Somebody who has nothing more to do here walks out of the picture.
func walks_off(n: NPC, v: float) -> void:
	var way := 1.0 if n.position.x > room.cam_x else -1.0
	var x: float = room.cam_x + way * (room.view_width() * 0.5 + 50.0)
	n.facing = int(way)
	n.rest_pose = "walk"
	var tw := n.create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tw.tween_property(n, "position:x", x, absf(x - n.position.x) / v)
	tw.tween_callback(room.remove_npc.bind(n))

# ---------------------------------------------------------------- the curb
## Where he sits down when it is over, and where Nico stands then.
func curb() -> Vector2:
	return room.clamp_ground(Vector2(clampf(b.position.x, room.cam_left() + 90.0, room.cam_right() - 90.0), room.walk_top + 10.0))

func beside(at: Vector2) -> Vector2:
	var s := 1.0 if nico().position.x > at.x else -1.0
	return room.clamp_ground(at + Vector2(s * 40.0, 14.0))

## He gets up and goes to the curb, and Nico comes along; nobody waits for the two of them, his words begin on the way.
func sit() -> void:
	seated = false
	_settle()
	await kind.wait(16)

func _settle() -> void:
	var _me := self
	var k := kind
	await k.until(func(): return b.state in ["idle", "walk"], 90)
	if not k.alive():
		return
	var at := curb()
	_bring(k, nico(), beside(at), at.x)
	await k.calls.walk(room, b, at, 95.0)
	if not k.alive() or not await k.until(func(): return with_him, 150) and not k.alive():
		return
	face(nico().position.x - b.position.x)
	b.scripted_anim = rests()
	seated = true

func _bring(k: CallHat, who: Actor, to: Vector2, look: float) -> void:
	var _me := self
	await k.calls.walk(room, who, to, 95.0)
	if k.alive() and is_instance_valid(who):
		who.facing = 1 if look > who.position.x else -1
		with_him = true

## How he sits there.
func rests() -> String:
	return "beaten"

## A picture in the street that has done its work: it goes, and nobody keeps its place in the list.
static func let_go(n: Node) -> void:
	After.world.room.remove_thing(n)

## Something that flies along a marked lane with the front of its strip: mackerel, the cover of a dish.
class Flyer extends Node2D:
	var mark: LaneHazard
	var z := 24.0
	var pic := Sprite2D.new()

	static func along(r: Node, m: LaneHazard, id: String, height: float = 24.0) -> Flyer:
		var f := Flyer.new()
		f.mark = m
		f.z = height
		var w := SpriteLib.weapon_info(id)
		f.pic.texture = w.texture
		f.pic.scale = Vector2(w.scale, w.scale)
		f.pic.visible = false
		f.add_child(f.pic)
		r.add_thing(f)
		return f

	func tick() -> void:
		if not is_instance_valid(mark) or mark.over_now:
			mark = null
			HatMan.let_go(self)
			return
		position = Vector2(mark.front_x(), mark.position.y + 2.0)
		pic.visible = mark.t > mark.warn
		pic.position.y = -z
		pic.rotation += 0.3 * signf(mark.arrow.x)
