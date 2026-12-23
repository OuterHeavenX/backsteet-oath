class_name BtCompany
extends Node
## THE LAST EVENING of the Big Top (docs/after_hours/2_bigtop.md 8.9 and 8.10): Tess fights along, the whole company comes back two by
## two, then Benny, the hand that pulls Nico up, OURS!, and the bow. bigtop.gd has one of these for evening 8 and asks it at the
## moments below; everything else (bouts, pauses, losing, pay, sheet) is an evening like the others.
##
## What runs in a fight runs in tick(), so it stands still in menus and in the moment of a hard blow; what is a scene waits, and asks
## tent.mine(r) behind every wait. The numbers are own.num.company, places own.lists (pies), the words bt_ours, bt_pairs, bt_e8_*, bt_bow.

const PAIRS := [["rhea", "lou"], ["duke", "otto"], ["jett", "mae"], ["kowal", "birdie"]]
const MIKE := Vector2(793, 216)       # Harold stands on the podium where she sits on the other evenings: he hides her painted twin
const PODIUM := 46.0
const STOOL := Rect2(315, 162, 38, 62)      # where Benny sits in the picture of the show
const HOUSE := "res://assets/bg2/bw_bigtop/base_0.webp"
const HERS := Color(1.0, 0.70, 0.84)
const PLACE := 264.0                  # where a guest stops behind the curtain
const LANE := 286.0                   # the Front Desk forms a line
const STEP := 32.0
const RING := Vector2(26, 12)
const CONTACT := 9                    # the tick of "swing" at which the bat arrives (tools/art2/chars/README.md)
const ONE_THROW := 40                 # what lands within so many ticks belongs to one throw
const FRONT := Vector2(640, 296)      # the two of them, when everybody bows
const ROW := Vector2(430, 240)        # the painted row of the company, its left foot
const KEYS := ["punch", "kick", "jump", "guard"]
const DateThings := preload("res://scripts/act4/date_things.gd")

var tent: AfterPart                  # bigtop.gd
var room: Node:
	get: return tent.world.room if tent != null and tent.world != null and is_instance_valid(tent.world) else null
var tess: Partner
var harold: AfterThing
var stool: Sprite2D                  # Benny's corner without Benny
var reached := 0                     # the pair he has got to (4 = Benny): AGAIN goes on there, nobody is beaten twice
var helped := false                  # she has given him her hand this evening
var lifting := false                 # .. and is doing so now
var owed := false                    # the house has shouted BRAVO, and there was nobody left to hit
var mark: LaneHazard                 # the gold ring of OURS!, while it closes
var swinging := {}                   # both of them in the middle of it: {t, at, both, dir}
var throw := {}                      # the men one throw has floored
var lined := 0                       # so many of the Front Desk have been told their place, -1 = there is no line
var let_go := 0                      # .. and so many have stepped out of it
var line_side := 1
var line_t := 0
var late := 0
var t := 0
var cut := false                     # SKIP
var things: Array = []               # what the bow has put into the ring

## Tess with her bat. She follows him as in Act IV (NPC "batter"); `goal` sends her somewhere else for a moment.
class Partner extends NPC:
	var goal := Vector2.INF
	var tent: AfterPart
	var every := 110
	var polite := false          # nobody hits a line that has not begun to move

	func _bat_along() -> void:
		strikes = tent != null and tent.fighting() and not polite
		strike_cd = mini(strike_cd, every)
		if swing_t > 0 or goal == Vector2.INF:
			if scripted_anim == "run":
				scripted_anim = ""
			super()
			return
		strike_cd -= 1
		if strikes and strike_cd <= 0 and _strike():
			return
		var to := goal - position
		if to.length() <= 5.0:
			vel = vel.move_toward(Vector2.ZERO, 1400.0 * DT)
			scripted_anim = ""
			return
		vel = to.normalized() * minf(210.0, to.length() * 12.0)
		scripted_anim = "run"
		if absf(to.x) > 4.0:
			facing = 1 if to.x > 0.0 else -1

func _n(key: String, fallback: float = 0.0) -> float:
	return tent.num("company", key, fallback)

func _exit_tree() -> void:
	leave()

# ---------------------------------------------------------------- the frame asks
## Every try begins (the first bout, AGAIN, GO ON): Tess stands beside him with her bat, Harold is at the microphone.
func begin() -> void:
	_drop_ring()
	owed = false
	lifting = false
	lined = -1
	throw = {}
	var p: Player = room.player
	if tess == null or not is_instance_valid(tess):
		tess = room.spawn_npc("tess", "tess", p.position, {"body": Partner, "talk": false})
		tess.tent = tent
		tess.every = int(_n("tess_every", 110.0))
		tess.strikes_boss = _n("tess_guest", 0.03)
	tess.position = room.clamp_ground(p.position + Vector2(-p.facing * 44.0, 6.0))
	tess.scripted_anim = ""
	tess.wear_hat("tophat")
	_fights(true)
	tent.spot(tess, HERS)
	_reel("an_tess", false)
	if not is_instance_valid(stool):
		stool = _empty_stool()
	if harold == null or not is_instance_valid(harold):
		harold = AfterThing.put(room, "harold_box", MIKE, {"size": Vector2(40, 70), "lift": PODIUM, "color": Color("8a2f3a")})
	harold.position = MIKE
	if not room.trick.is_connected(_on_trick):
		room.trick.connect(_on_trick)

func _fights(on: bool) -> void:
	tess.goal = Vector2.INF
	tess.vel = Vector2.ZERO
	tess.strike_cd = 60
	tent.bat(room, on)

## Once an evening, before the first bell: Harold is wheeled to the desk. False = the evening is over.
func opening(r: int) -> bool:
	_fights(false)
	tess.position = Vector2(MIKE.x - 44.0, 228)
	tess.facing = 1
	harold.position = MIKE + Vector2(92, 0)
	Audio.sfx("barrel_roll", -12.0)
	await harold.move_to(MIKE.x, 110.0)
	if not tent.mine(r):
		return false
	harold.position = MIKE
	Audio.sfx("land", -10.0)
	if _first("bt_e8_desk") and not await _boxes("bt_e8_desk", r):
		return false
	_fights(true)
	return await tent.wait(room, 0.5) and tent.mine(r)

## Bout 0 or 1 begins. The Front Desk forms a line, and three pies lie about.
func bout(i: int) -> void:
	lined = -1
	if i != 1:
		return
	lined = 0
	let_go = 0
	line_t = 0
	for at in tent.own().lists.get("pies", []):
		room.spawn_weapon_pickup("cream_pie", Vector2(float(at[0]), float(at[1])), -1, 0.0)

## Every tick of a bout and of the main event.
func tick() -> void:
	t += 1
	harold.frame = 1 if int(tent.show.get("talking")) > 0 else 0
	_stand_in_line()
	tess.polite = lined > 0 and let_go == 0
	_ours()
	_send_tess()

# ---------------------------------------------------------------- Tess
## When her bat is ready she goes round whoever is nearest to him: the man stands between the two of them, and Nico always sees him.
func _send_tess() -> void:
	if mark != null or not swinging.is_empty():
		return
	tess.goal = Vector2.INF
	if tess.batting() or tess.bat_wait > 0 or tess.strike_cd > 26 or tess.polite:
		return
	var p: Player = room.player
	var near: Actor = null
	for a in _foes():
		if a.is_hittable() and not a.is_airborne() and a.state != "knockdown" and a.position.distance_to(p.position) < 150.0 \
				and (near == null or a.position.distance_to(p.position) < near.position.distance_to(p.position)):
			near = a
	if near == null:
		return
	var side := 1.0 if near.position.x >= p.position.x else -1.0
	var x := near.position.x + side * 27.0
	if x < room.edge_west() + 14.0 or x > room.edge_east() - 14.0:      # no room behind him: from this side, and a little further back
		x = near.position.x - side * 30.0
		tess.goal = room.clamp_ground(Vector2(x, near.position.y - 9.0))
		return
	tess.goal = room.clamp_ground(Vector2(x, near.position.y - 3.0))

## Whoever can still be hit. A guest who has tapped out is no foe any more.
func _foes() -> Array:
	return room.actors.filter(func(a): return is_instance_valid(a) and a is Enemy and a.team == Actor.TEAM_ENEMY and not a.dead and not a.counted \
			and not (a is Boss and a.brain is BtGuest and a.brain.out))

# ---------------------------------------------------------------- bout 2: one at a time, gentlemen
## They come out of the curtain and stand in one lane, away from him, Mr. Tuck first; then they step up one by one. Whoever is hit
## leaves the line by himself, and so does everybody a pie rolls over.
func _stand_in_line() -> void:
	if lined < 0:
		return
	var men: Array = tent.men
	var p: Player = room.player
	while lined < men.size():
		if lined == 0:
			line_side = 1 if p.position.x < 640.0 else -1
		if is_instance_valid(men[lined]) and men[lined].state in ["idle", "walk"]:
			men[lined].seek_spot = Vector2(640.0 + line_side * STEP * lined, LANE)
		lined += 1
		line_t = 0
		late = 0
	if lined < 5:
		return
	var waiting := 0
	var there := true
	for i in men.size():
		var e = men[i]
		if is_instance_valid(e) and not e.dead and e.seek_spot != Vector2.INF:
			waiting += 1
			if e.position.distance_to(e.seek_spot) > 6.0:
				there = false
			else:
				e.facing = -line_side if absf(p.position.x - e.position.x) < 8.0 else (1 if p.position.x > e.position.x else -1)
	if waiting == 0:
		lined = -1
		return
	late += 1
	if line_t == 0 and not there and late < 240:      # the last one is still on his way
		return
	if line_t == 0:
		tent.show.air("queue")
	line_t += 1
	var first: bool = let_go == 0
	var free: Array = men.slice(0, let_go).filter(func(e): return is_instance_valid(e) and not e.dead)
	if line_t < int(_n("line_first", 150.0) if first else _n("line_next", 210.0)) and (first or not free.is_empty()):
		return
	line_t = 1
	if let_go < men.size() and is_instance_valid(men[let_go]):
		men[let_go].seek_spot = Vector2.INF
	let_go += 1

## Star c: one throw, hit on by her bat or not, that floors three.
func _on_trick(what: String, target: Node, res: String, floored: bool) -> void:
	if not what in ["thrown", "thrown_body"] or not floored or not res in ["hit", "armor"] or not tent.fighting():
		return
	if throw.is_empty() or throw.what != what or t - int(throw.at) > ONE_THROW:
		throw = {"what": what, "men": {}}
	throw["at"] = t
	throw.men[target.get_instance_id()] = true
	if throw.men.size() == 3:
		tent.show.count("three")

# ---------------------------------------------------------------- OURS!
## BRAVO. In this evening the house does not throw anything: OURS! It waits until there is somebody to hit.
func ours() -> void:
	owed = true

func _ours() -> void:
	if not swinging.is_empty():
		_swing()
		return
	var p: Player = room.player
	if mark == null:
		if owed and p.hp > 0 and not p.has_meta("scripted_freeze") and _foes().any(func(a): return a.is_hittable()):
			_open()
		return
	if not is_instance_valid(mark) or mark.over_now:      # somebody has swept the ring
		_drop_ring()
		owed = true
		return
	if p.hp <= 0:
		return
	if p.state in ["knockdown", "getup"] or p.has_meta("scripted_freeze"):      # she waits for him
		mark.t -= 1
		return
	var half := int(_n("ours_window", 22.0) * 0.5)
	var off := mark.t - mark.warn
	var there := absf(p.position.x - mark.position.x) <= RING.x + 8.0 and absf(p.position.y - mark.position.y) <= RING.y + 6.0
	room.withdraw("ours")
	if off > half:
		_begin_swing(false)
	elif off >= -half and there and not p.is_airborne():
		if p.control_enabled and p.tickc - maxi(int(p.last_press.punch), int(p.last_press.kick)) <= 2:
			_begin_swing(true)
		else:
			room.offer("ours", _word(0), _word(0), p, _begin_swing.bind(true), Vector2(60, 40))

static func _word(i: int) -> String:
	return str(Content.bubbles.bt_ours[i][1])

## Half-way between the two, never far from him.
func _open() -> void:
	owed = false
	var p := (room.player as Player).position
	var way := tess.position - p
	if absf(way.x) < 24.0:
		way.x = 24.0 * (1.0 if way.x >= 0.0 else -1.0)
	var c := p + way.limit_length(minf(_n("ours_reach", 90.0), way.length() * 0.5))
	c = Vector2(clampf(c.x, room.edge_west() + 44.0, room.edge_east() - 44.0), clampf(c.y, room.walk_top + 18.0, room.walk_bot - 14.0))
	mark = LaneHazard.ring(room, c, RING, {"warn": tent.own().num.company.get("ours_close", [90, 120]), "act": "mark", "active": 999,
		"look": "gold", "cue": "close", "warn_sfx": "tell_unblock"})
	tess.goal = c + Vector2(13.0 * signf(way.x), -2.0)
	tent.make_room(room, tess)
	room.call_out(tess, _word(0), 1.8)

func _drop_ring() -> void:
	if room != null:
		room.withdraw("ours")
	if is_instance_valid(mark):
		mark.cancel()
	mark = null
	if not swinging.is_empty():
		swinging = {}
		_arms_down()
	if tess != null and is_instance_valid(tess):
		tess.goal = Vector2.INF

func _arms_down() -> void:
	if room != null and is_instance_valid(room.player):
		room.player.set_calm({})
		room.release_camera()
	if tess != null and is_instance_valid(tess):
		tess.scripted_anim = ""

## Back to back: his fist goes one way, her bat the other. When he was not there she does it alone.
func _begin_swing(both: bool) -> void:
	if mark == null or not is_instance_valid(mark):
		return
	var p: Player = room.player
	var at := mark.position
	mark.cancel()
	mark = null
	room.withdraw("ours")
	var dir := -1 if p.position.x <= tess.position.x else 1      # the side he stands on
	swinging = {"t": 0, "at": at, "both": both, "dir": dir, "from": p.position, "her": tess.position}
	tess.goal = Vector2.INF
	tess.vel = Vector2.ZERO
	tess.swing_t = 26
	tess.facing = -dir
	if both:
		if p.carried_actor != null:
			p.release_carried()
		p.set_state("idle")
		p.vel = Vector2.ZERO
		p.z = 0.0
		p.facing = dir
		p.invuln = CONTACT + 1          # from then on everybody near is off his feet, and nobody blinks in this picture
		p.set_calm({"speed": 0.0, "pose": "punch_c", "drop": false})
		room.focus_camera(at.x, 1.16)
	Audio.sfx("whoosh", -2.0)

func _swing() -> void:
	var s := swinging
	s.t += 1
	var p: Player = room.player
	var dir: int = s.dir
	var u := minf(float(s.t) / 6.0, 1.0)
	tess.position = (s.her as Vector2).lerp(s.at + Vector2(-dir * 11.0, -1.0), u)
	tess.facing = -dir
	tess.scripted_anim = "swing"
	if s.both:
		p.position = (s.from as Vector2).lerp(s.at + Vector2(dir * 11.0, 0.0), u)
		p.facing = dir
	if s.t == CONTACT:
		_lands(s.at, s.both)
	elif s.t >= 30:
		swinging = {}
		tess.swing_t = 0
		p.invuln = maxi(p.invuln, 30 if s.both else 0)
		_arms_down()

func _lands(at: Vector2, both: bool) -> void:
	var wide := _n("ours_wide", 130.0)
	var part := 1.0 if both else 0.5
	room.big_word(_word(0), at + Vector2(0, -104), 1.3 if both else 0.8, Color(1.0, 0.86, 0.32), 40 if both else 26)
	Audio.sfx("weapon_hit_blunt", 4.0)
	Audio.sfx("punch_heavy", 2.0 if both else -4.0)
	var wave := Wave.new()
	wave.position = at
	wave.reach = wide if both else wide * 0.7
	wave.z_index = -4
	room.add_child(wave)
	for a in _foes():
		var off: Vector2 = a.position - at
		if Vector2(off.x, off.y * 1.4).length() > wide or a.frozen or not a.is_hittable():
			continue
		a.receive_hit(room.hazard_actor, {"power": 0.0, "ours": true, "knockdown": true, "unblockable": true, "kb": 210 if both else 140, "launch": 230 if both else 160,
			"hitstun": 30, "sfx": "", "fx": "hit_heavy", "hitstop": 0}, a.max_hp * part * _n("ours_guest" if a.is_boss else "ours_man", 0.14) \
			/ maxf(a.defense_factor() * a.incoming_mult(), 0.05), 1 if off.x >= 0.0 else -1)
		if a is Boss and both:
			a.tired = int(_n("ours_stun", 120.0))      # he is on his feet again, and has no breath to use them
	room.call_out(tess, "")            # the word is in the air already
	if not both:
		room.do_hitstop(4)
		tent.make_room(room, tess)
		room.call_out(tess, _word(1), 1.8)
	else:
		room.player.invuln = 0
		room.player.body.modulate.a = 1.0
		room.do_hitstop(13)
		room.shake(5)
		Audio.sfx("crowd_cheer", -1.0)
		tent.crowd("up", "clap")
		tent.show.count("ours")
		tent.show.air("ours")
	var p: Player = room.player
	if p.hp < p.max_hp * tent.num("gift", "peanuts_under", 0.5) and tent.show.has_method("gift"):
		tent.show.gift()

## What the two of them send over the sawdust: a gold ring that runs outwards and is gone.
class Wave extends Node2D:
	var reach := 130.0
	var k := 0.1

	func _physics_process(d: float) -> void:
		if get_tree().paused:
			return
		k += d / 0.55
		queue_redraw()
		if k >= 1.0:
			queue_free()

	func _draw() -> void:
		var r := reach * (1.0 - pow(1.0 - minf(k, 1.0), 2.5))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.5))
		draw_circle(Vector2.ZERO, r, Color(1.0, 0.86, 0.36, 0.34 * (1.0 - k * k)))
		for i in 3:
			draw_arc(Vector2.ZERO, maxf(r - i * 9.0, 1.0), 0.0, TAU, 48, Color(1.0, 0.92, 0.55, (1.0 - i * 0.28) * (1.0 - k * k)), 7.0 - i * 2.0)
		for i in 12:
			var way := Vector2.from_angle(TAU * i / 12.0 + 0.13)
			draw_line(way * r * 0.72, way * r * 1.04, Color(1.0, 0.95, 0.7, 0.9 * (1.0 - k * k)), 4.0)

# ---------------------------------------------------------------- the main event
## All of them, two by two, then Benny. False = this try is over.
func main_event(r: int) -> bool:
	tent.state = "hello"
	if tent.tries == 0 and reached == 0:
		tent._ring_says(3)
		if not await tent.tap_wait(1.6, r):
			return false
		if tent._met(8) < 1:
			tent._meet(1)
			if not await _boxes("bt_e8_hello", r):
				return false
	for i in range(mini(reached, PAIRS.size()), PAIRS.size()):
		reached = i
		if not await _pair(i, r):
			return false
	reached = PAIRS.size()
	return await _benny(r)

func _pair(i: int, r: int) -> bool:
	var ids: Array = PAIRS[i]
	if not await _come(ids, _n("hp", 0.35), r):
		return false
	var at: Array = tent.own().lists.tricks_at
	for k in 2:
		tent.guests[k].visit = int(at[0 if ids[k] == "lou" else k])      # Lou leads the sisters' trick
		var row: Array = Content.bubbles.bt_pairs[i * 2 + k]
		tent.make_room(room, tent.guests[k].b)
		room.call_out(tent.guests[k].b, str(row[1]), 2.0)
	if i > 0:
		tent.show.air("pair")
	return await _fight(r) and await _go_home(r)

## Whoever was here last makes room in the memory, the curtain bulges, and the next ones walk out of it. They do nothing yet.
func _come(ids: Array, share: float, r: int) -> bool:
	tent.state = "hello"
	await room.change_cast(["tess"] + ids)
	if not tent.mine(r):
		return false
	room.vis.life.play("curtain", "bulge", "breathe")
	Audio.sfx("cloth", -4.0)
	tent.call_guests(ids, share)
	for g in tent.guests:
		tent.spot(g.b, tent.GLOW.get(g.id, tent.WARM))
		g.b.invuln = 120
		_walk_out(g, r)
	if not await tent.until(room, func(): return not tent.mine(r) or tent.guests.all(func(g): return is_instance_valid(g.b) and g.b.position.y >= PLACE - 1.5), 5.0):
		return false
	return tent.mine(r)

func _walk_out(g: BtGuest, r: int) -> void:
	g.b.hold = true
	g.b.modulate.a = 0.0
	await g._stride(Vector2(g.b.position.x, PLACE), 78.0, r)

## The bell. True when the last of them has had enough and Nico stands (or is being helped up).
func _fight(r: int) -> bool:
	tent.state = "guest"
	tent.bell()
	for g in tent.guests:
		g.b.hold = false
		g.b.invuln = 0
	return await tent.until(room, func(): return not tent.mine(r) or (tent.guests.all(func(g): return g.out) and room.player.hp > 0 and not lifting)) \
			and tent.mine(r)

## They get up, bow to the two of them and leave through the curtain. Nobody waits for them: the next ones come out of it meanwhile.
func _go_home(r: int) -> bool:
	tent.state = "hello"
	tent._heal(_n("heal", 0.1))
	Audio.sfx("applause", -5.0)
	room.boss_active = false
	room.boss_actors.clear()
	tent.world.boss_bar(null)
	var two: Array = tent.guests.filter(func(g): return is_instance_valid(g.b)).map(func(g): return g.b)
	for b in two:
		b.lie_time = 0
		b.hold = true
	await tent.until(room, func(): return not tent.mine(r) or two.all(func(b): return not is_instance_valid(b) or b.state in ["idle", "walk"]), 1.6)
	if not tent.mine(r):
		return false
	var ticks := 54 if two.any(func(b): return is_instance_valid(b) and b.has_pose("bow")) else 34
	for k in ticks:
		for b in two:
			if is_instance_valid(b):
				_bend(b, float(k + 1) / ticks)
		await room.get_tree().physics_frame
		if not tent.mine(r):
			return false
	for b in two:
		if is_instance_valid(b):
			tent.send_out(b, 0, [Vector2(clampf(b.position.x, 610.0, 670.0), 250.0), Vector2(640, 222)])
	tent.guests = []
	return true

## A bow towards the two of them, `k` = how much of it is over (0 to 1): everybody has their own; who has no drawing of one bends from the feet.
func _bend(b: Actor, k: float) -> void:
	b.facing = 1 if room.player.position.x >= b.position.x else -1
	if b.has_pose("bow"):
		b.scripted_anim = "bow" if k < 0.92 else ""
		return
	b.scripted_anim = "talk"
	b.lean = 0.42 * sin(PI * k) * b.facing

# ---- and Benny
func _benny(r: int) -> bool:
	tent.state = "hello"
	if tent.tries == 0 and not await tent.wait(room, 1.3) or not tent.mine(r):      # that was everybody
		return false
	_reel("an_benny", false)
	if is_instance_valid(stool):
		stool.visible = true            # .. but his stool is empty
	if not await _come(["benny"], 1.0, r):
		return false
	tent.show.air("benny")
	var g: BtGuest = tent.guests[0]
	if _first("bt_benny_in"):
		if not await _boxes("bt_benny_in", r):
			return false
	else:
		tent.make_room(room, g.b)
		room.call_out(g.b, str(Content.bubbles.bt_benny[6][1]), 2.0)
	if is_instance_valid(g.b):
		g.b.lose_hat(-1)                # the towel
		Audio.sfx("cloth", -2.0)
	return await _fight(r)

## Has he never heard this before? From now on he has.
func _first(id: String) -> bool:
	if not tent.book().get("seen") is Dictionary:
		tent.book()["seen"] = {}
	if tent.book().seen.has(id):
		return false
	tent.book().seen[id] = 1
	return true

## Words in boxes. Nobody moves meanwhile.
func _boxes(id: String, r: int) -> bool:
	room.set_cutscene(true)
	var ok: bool = await tent.say(room, id) and tent.mine(r)
	if tent.valid(room):
		room.set_cutscene(false)
	return ok

# ---------------------------------------------------------------- her hand
## Nico has gone down in the main event. True = it is not over, she has given him her hand (once an evening).
func fallen() -> bool:
	if helped or tess == null or not is_instance_valid(tess):
		return false
	helped = true
	lifting = true
	var r: int = tent.run
	var p: Player = room.player
	_drop_ring()
	tent.state = "hand"                # not a fight for the moment: every trick breaks off and tidies up
	tent.show.points = tent.num("applause", "floor", 10.0)
	tent.crowd("sit")
	tent._hush()
	Audio.sfx("crowd_ooh", -4.0)
	Audio.duck_music(true)
	room.vis.set_darkness(0.42, 0.5)
	room.focus_camera(p.position.x, 1.2)
	var away := _foes()
	for a in away:
		a.hold = true
	_step_back(away, r)
	_fights(false)
	var side := -p.facing              # he lies on his back, and that is where his head is
	if absf(p.position.x + side * 32.0 - 640.0) > 290.0:
		side = -side
	await tent.walk(room, tess, p.position + Vector2(side * 32.0, 2.0), 190.0, "run")
	if not tent.mine(r):
		return true
	tess.facing = -side
	tent.pose(tess, "hold_hand")
	var line: Array = Content.bubbles.bt_e8_up[0]
	var ticks := _n("up_ticks", 110.0)
	tent.make_room(room, tess)
	room.call_out(tess, str(line[1]), ticks / 60.0 + 0.4)
	if not await tent.wait(room, ticks / 60.0) or not tent.mine(r):
		return true
	p.facing = side
	tent.get_up(room, _n("up_hp", 0.35))
	Audio.sfx("cloth", -3.0)
	if not await tent.wait(room, 0.45) or not tent.mine(r):
		return true
	Audio.duck_music(false)
	room.vis.set_darkness(tent.num("lights", "dark", 0.72), 0.3)
	room.release_camera()
	for a in away:
		if is_instance_valid(a):
			a.hold = false
			a.scripted_anim = ""
	_fights(true)
	lifting = false
	tent.state = "guest"
	tent.show.air("floored")
	tent.show.warm(100.0)              # the house comes down, and that is OURS!
	return true

## Everybody keeps his distance, at least `up_away` from him.
func _step_back(who: Array, r: int) -> void:
	var p: Vector2 = room.player.position
	var far := _n("up_away", 80.0) + 6.0
	var goals := {}
	for a in who:
		if absf(a.position.x - p.x) >= far:
			continue
		var side := 1.0 if a.position.x >= p.x else -1.0
		if p.x + side * far < room.edge_west() + 12.0 or p.x + side * far > room.edge_east() - 12.0:
			side = -side
		goals[a] = p.x + side * far
	while lifting and tent.mine(r) and tent.valid(room):
		for a in goals:
			if not is_instance_valid(a) or a.is_airborne() or not a.state in ["idle", "walk"]:
				continue
			var there: bool = absf(goals[a] - a.position.x) < 2.0
			a.position.x = move_toward(a.position.x, goals[a], 1.5)
			a.scripted_anim = "" if there else "walk"
			a.facing = (1 if p.x >= a.position.x else -1) if there else (1 if goals[a] > a.position.x else -1)
		await get_tree().physics_frame

# ---------------------------------------------------------------- the bow
## Benny has lowered his hands: everybody comes out, and they bow. False = the evening is over.
func bow(r: int) -> bool:
	var first: bool = tent._met(8) < 2
	tent._meet(2)
	tent._win()                        # before the first word: whoever skips it or closes the game has it
	_drop_ring()
	_fights(false)
	cut = false
	var skip = DateThings.Skipper.new()      # a touch screen has no buttons in a scene that could cut it short
	skip.quiet = true
	skip.room = room
	skip.pressed.connect(func(): cut = true)
	tent.world.add_child(skip)
	await _bowing(first, r)
	if is_instance_valid(skip):
		skip.queue_free()
	if not tent.valid(room):
		return false
	room.withdraw("bow")
	room.act_end()
	room.set_cutscene(false)
	if is_instance_valid(room.player):
		room.player.set_calm({})
	if tent.mine(r) and cut:           # what he has not seen stands there all the same
		room.vis.set_darkness(1.0, 0.2)
		_row()
	return tent.mine(r)

func _bowing(first: bool, r: int) -> void:
	var p: Player = room.player
	var benny: Actor = tent.guests[0].b if not tent.guests.is_empty() and is_instance_valid(tent.guests[0].b) else null
	room.set_cutscene(true)
	tent.show.set("stand", 6000)       # the tiers are on their feet, and stay there
	Audio.sfx("crowd_cheer", -3.0)
	# 1  he holds up their arms
	var arrived := [0]
	for go in [[p, Vector2(616, 292)], [tess, Vector2(664, 292)], [benny, Vector2(640, 288)]]:
		if go[0] == null:
			arrived[0] += 1
			continue
		(func():
			await room.walk_to(go[0], go[1], 105.0)
			arrived[0] += 1).call()
	await tent.until(room, func(): return arrived[0] >= 3 or cut or not tent.mine(r), 4.0)
	if not _on(r):
		return
	p.facing = 1
	tess.facing = -1
	if first:
		await tent.say(room, "bt_benny_out")
		if not _on(r):
			return
		room.set_cutscene(true)
	for who in [[p, "point_up"], [tess, "point_up"], [benny, "cheer"]]:
		if who[0] != null:
			tent.pose(who[0], who[1])
	Audio.sfx("applause", -1.0)
	if not await _w(1.5, r):
		return
	# 2  dark, and with the light the whole company stands there
	room.vis.set_darkness(0.2, 0.12)
	Audio.sfx("lamp_off", -6.0)
	if not await _w(0.35, r):
		return
	_row()
	if benny != null:
		tent.pose(benny, "stand")
		benny.position = Vector2(412, 243)
		benny.facing = 1
	tent.pose(p, "")
	tent.pose(tess, "")
	p.position = FRONT + Vector2(-11, 0)
	tess.position = FRONT + Vector2(11, 0)
	p.facing = 1
	tess.facing = -1
	tess.wear_hat("")                  # one bows without it
	room.vis.set_darkness(1.0, 0.25)
	Audio.sfx("lamp_on", -4.0)
	Audio.sfx("crowd_cheer", 0.0)
	if not await _w(1.0, r):
		return
	# 3  he does not know how
	if first:
		await tent.say(room, "bt_bow")
		if not _on(r):
			return
	# 4  three times, by himself or by itself
	if not await _bows(3 if first else 1, r, benny):
		return
	if not first:
		_lights_run()
		return
	# 5  flowers, and their own words
	for i in 7:
		_flower(i, r)
	room.set_cutscene(true)
	room.pair_start("nico", "tess", "bow", FRONT)
	if not await _w(1.1, r):
		return
	room.pair_end(true)
	tent.pose(p, "hold_hand_back")
	tent.pose(tess, "hold_hand")
	p.facing = 1
	tess.facing = -1
	await tent.say(room, "bt_e8_bye")
	if not _on(r):
		return
	# 6  the last string of bulbs
	_lights_run()
	await _w(1.6, r)

func _on(r: int) -> bool:
	return not cut and tent.mine(r) and tent.valid(room)

## Waits. False = SKIP, or the evening is over.
func _w(secs: float, r: int) -> bool:
	await tent.until(room, func(): return not _on(r), secs)
	return _on(r)

func _bows(n: int, r: int, benny: Actor) -> bool:
	var p: Player = room.player
	var row: AfterThing = things[0]
	for i in n:
		room.set_cutscene(false)
		p.set_calm({"speed": 0.0, "pose": "hold_hand_back", "keys": KEYS, "drop": false})
		p.facing = 1
		tent.pose(tess, "hold_hand")
		tess.facing = 1
		tess.position = FRONT + Vector2(-11, 0)      # he learns it from her: she stands behind him, both look at the tiers
		p.position = FRONT + Vector2(11, 0)
		if not await _press(str(tent.own().sheet.bow), 360, r):
			return false
		tent.show.say("bt_bow", str(i + 1))
		row.frame = 1
		room.pair_start("nico", "tess", "bow", FRONT)
		Audio.sfx("applause", -5.0 + 2.5 * i)
		if i > 0:
			Audio.sfx("crowd_cheer", -5.0 + 2.5 * i)
		var there := benny != null and is_instance_valid(benny)
		var stood := benny.scripted_anim if there else ""
		if there and benny.has_pose("bow"):
			benny.scripted_anim = "bow"
		for k in 48:
			if there and is_instance_valid(benny) and not benny.has_pose("bow"):
				benny.lean = 0.42 * sin(PI * (k + 1) / 48.0)
			if not await _w(1.0 / 60.0, r):
				return false
		row.frame = 2
		if not await _w(0.35, r):
			return false
		row.frame = 0
		if there and is_instance_valid(benny):
			benny.scripted_anim = stood
		room.pair_end(true)
	return true

## The word lies on ACTION, any button does it, and after `limit` ticks it goes by itself.
func _press(word: String, limit: int, r: int) -> bool:
	var p: Player = room.player
	var done := [false]
	room.offer("bow", word, word, p, func(): done[0] = true, Vector2(9999, 9999))
	var k := 0
	while k < limit and not done[0] and _on(r):
		if not room.get_tree().paused:
			k += 1
			for a in KEYS:
				if k > 12 and p.consume(a):
					done[0] = true
		await room.get_tree().physics_frame
	if tent.valid(room):
		room.withdraw("bow")
	return _on(r)

## Ten people hand in hand, painted as one; its picture hangs from its upper left corner.
func _row() -> void:
	if not things.is_empty():
		return
	var row := AfterThing.put(room, "company", ROW, {"size": Vector2(420, 72), "lift": 72.0})
	things.append(row)

func _flower(i: int, r: int) -> void:
	if not await _w(0.12 + i * 0.22, r):
		return
	var from := Vector2(400.0 + i * 82.0, 350)
	var to := Vector2(566.0 + i * 25.0, 306.0 + (i % 3) * 9.0)
	var f := AfterThing.put(room, "bouquet", from, {"size": Vector2(14, 16), "frame": i % 3, "color": Color("e86a8a")})
	things.append(f)
	for k in 40:
		var u := (k + 1) / 40.0
		if not is_instance_valid(f) or not tent.mine(r):
			return
		f.position = from.lerp(to, u)
		f.lift = 4.0 * 74.0 * u * (1.0 - u)
		await get_tree().physics_frame
	Audio.sfx("cloth", -12.0)

## The eighth string of bulbs runs up to the crown.
func _lights_run() -> void:
	var r: int = tent.run
	for i in 3:
		var s: Sprite2D = room.vis.life.take_still("string8_%d" % (i + 1))
		if s != null:
			s.modulate.a = 0.0
			s.create_tween().tween_property(s, "modulate:a", 1.0, 0.3)
		Audio.sfx("lamp_on", -5.0, 0.0)
		if not await _w(0.4, r):
			return

# ---------------------------------------------------------------- small things
## One of the painted people of the tent stands up, or sits there again.
func _reel(id: String, on: bool) -> void:
	if room == null or room.vis == null or room.vis.life == null:
		return
	for x in room.vis.life.reels:
		if x.name == id and is_instance_valid(x.spr):
			x.spr.visible = on

## In the picture of the show Benny is painted on his stool, in the one of the lit house the stool stands there alone: a piece of that one,
## in the light of the show and with soft edges, takes him out of the picture. (To go when there is a still "benny_up".)
func _empty_stool() -> Sprite2D:
	var on: Node = null
	for x in room.vis.life.reels:
		if x.name == "an_benny" and is_instance_valid(x.spr):
			on = x.spr.get_parent()
	var whole := load(HOUSE) as Texture2D if on != null and ResourceLoader.exists(HOUSE) else null
	if whole == null:
		return null
	var im := whole.get_image()
	if im.is_compressed():
		im.decompress()
	im = im.get_region(Rect2i(int(STOOL.position.x * 3.0), int((STOOL.position.y + 28.0) * 3.0), int(STOOL.size.x * 3.0), int(STOOL.size.y * 3.0)))
	im.convert(Image.FORMAT_RGBA8)
	for y in im.get_height():
		for x in im.get_width():
			var c := im.get_pixel(x, y)
			var edge := minf(minf(x, im.get_width() - 1 - x), minf(y, im.get_height() - 1 - y))
			im.set_pixel(x, y, Color(c.r * 0.36, c.g * 0.23, c.b * 0.52, clampf(edge / 8.0, 0.0, 1.0)))
	var s := Sprite2D.new()
	s.texture = ImageTexture.create_from_image(im)
	s.centered = false
	s.position = STOOL.position
	s.scale = Vector2.ONE / 3.0
	s.visible = false
	on.add_child(s)
	return s

## What a bell may cut short: a swing goes on to its end, a ring closes another time. And his voice comes from the top of his box, not
## from the middle of it.
func _physics_process(_d: float) -> void:
	if room == null or tess == null or get_tree().paused:
		return
	if not tent.fighting():
		if not swinging.is_empty() and room.hitstop <= 0:
			_swing()
		elif mark != null:
			_drop_ring()
			owed = true
	var desk: Array = tent.own().lists.desk
	for x in room.bubbles:
		if is_instance_valid(x) and x.spot == Vector2(float(desk[0]), float(desk[1])):
			x.spot = Vector2(MIKE.x, MIKE.y - PODIUM - 72.0)

## The evening is over, however it ended.
func leave() -> void:
	cut = true
	lifting = false
	if room == null:
		return
	_drop_ring()
	if room.trick.is_connected(_on_trick):
		room.trick.disconnect(_on_trick)
	Audio.duck_music(false)
	for x in things + [harold]:
		if is_instance_valid(x):
			x.gone()
	things.clear()
	harold = null
	if tess != null and is_instance_valid(tess):
		room.remove_npc(tess)
	tess = null
	if is_instance_valid(stool):
		stool.queue_free()
	stool = null
	_reel("an_tess", true)
	_reel("an_benny", true)
