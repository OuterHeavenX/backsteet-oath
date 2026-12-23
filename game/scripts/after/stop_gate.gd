extends LineKit
## THE BARRIER: five barriers shut the tunnel and will not open for 40 seconds. Every man on the floor makes it three less; at 0:00 they
## swing up, and whoever still stands steps to the wall and salutes.
## After Opening Day THE TURNSTILE: ten people come through, a ticket over their heads or an excuse. The four without are stopped, with
## ACTION or with any blow near them (his hand stops an inch off). Every second one runs, for as long as his breath lasts.

const S := 130.0                     # where it stands
const EXCUSES := 4

var _bars: Array = []
var _left := -1                      # ticks until it opens, -1 = the clock does not run yet
var _floored := 0
var _next := 0
var _pool: Array = []
# the turnstile
var _arm: AfterThing
var people: Array = []               # {who, bad, words, state: come, talk, run, on, gone, t}
var stopped := 0
var _due := 0
var _clicks := 0
var _word: Dictionary = {}           # who the button is about

func setup() -> void:
	if line.day():
		_arm = thing("turnstile", at(300, 262), {"size": Vector2(40, 40)})
		mark(at(332, 290), 26.0, 10.0, 0.6)
		_deal()
		return
	for i in 5:
		_bars.append(thing("barrier_wait", at(S, 224 + 29 * i), {"size": Vector2(44, 26)}))
	room.set_arena(ox + S + 14.0, ox + LENGTH)
	_pool = ids(12)
	for i in mini(2, crew()):
		var e := put(_pool.pop_front(), at(S + 62, [262, 306][i]), {"hold": true})
		e.facing = 1
		pose(e, "attention")

func play() -> Dictionary:
	if line.day():
		return await _turnstile()
	await until(func(): return s_of(nico) < 400.0 or down() > 0 or standing().any(func(e): return not e.hold), 260)
	if not alive():
		return {}
	if not standing().is_empty():
		shout(standing()[0], "blocker")
	notice()
	_left = int(n("secs", 40.0) * 60.0)
	_next = 20
	if not await until(func(): return _left <= 0):
		return {}
	return {"coins": 2} if await _open() else {}

func tick() -> void:
	super()
	if line.day():
		_people()
	elif _left > 0:
		_hold_out()

# ---------------------------------------------------------------- the barrier
func _hold_out() -> void:
	_left -= 1
	while _floored < down():
		_floored += 1
		_left -= int(n("per_man", 3.0) * 60.0)
		_next = maxi(_next, 90)
		room.float_text(at(S + 20, 250), short("sx_sooner", int(n("per_man", 3.0))), UIKit.MUSTARD)
		Audio.sfx("click", -4.0)
	_left = maxi(0, _left)
	_next -= 1
	if _next <= 0 and _left > 120 and standing().size() < mini(4, crew()):
		_next = 50
		if _pool.is_empty():
			_pool = ids(12)
		send(_pool.pop_front(), 1)
	var secs := ceili(_left / 60.0)
	timer("sx_barrier", "%d:%02d" % [secs / 60, secs % 60])
	if _left % 60 == 0 and secs <= 5 and secs > 0:
		Audio.sfx("countdown_tick", -8.0)

func _open() -> bool:
	Audio.sfx("gong_soft")
	Audio.sfx("gate_fold", -4.0)
	Story.world.hud.set_timer("")
	for i in _bars.size():
		var tw := create_tween()
		tw.tween_interval(0.07 * i)
		tw.tween_property(_bars[i], "rotation", -1.45, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.7)
		tw.tween_property(_bars[i], "modulate:a", 0.0, 0.4)
	room.set_arena(ox, ox + LENGTH)
	var low: Array = []
	var wall: Array = []
	for e in men.duplicate():
		if is_instance_valid(e) and e.is_inside_tree() and not (e.dead and (e.state != "dead" or e.state_t > 69)):
			var f := stand_in(e)
			(low if f.get_meta("down") else wall).append(f)
	if wall.is_empty():
		return await rise(low.slice(0, 3))
	var spots: Array = []
	for f in wall:
		spots.append(Vector2(f.position.x, room.walk_top + 4.0))
	for k in 80:                          # to the wall, as if a train came through
		var there := true
		for i in wall.size():
			if step(wall[i], spots[i], 96.0):
				wall[i].facing = 1 if nico.position.x > wall[i].position.x else -1
				pose(wall[i], "salute")
			else:
				there = false
		if k == 20:
			for f in low:
				pose(f, "sit_wall")
		if there and k > 20:
			break
		if not await wait(1):
			return false
	room.call_out(wall[0], str(line.own().says_more.cleared[0]), 1.8)
	return await wait(70)

# ---------------------------------------------------------------- the turnstile
## Ten people in single file. Two of the excuses belong together, so those two walk one behind the other.
func _deal() -> void:
	var first := randi() % 9
	var where: Array = [first, first + 1]
	var rest: Array = range(10).filter(func(i): return not i in where)
	rest.shuffle()
	where.append_array(rest.slice(0, EXCUSES - 2))
	var others: Array = (words("gate", "excuse") as Array).duplicate()
	var pair := [others.pop_front(), others.pop_front()]
	others.shuffle()
	for i in 10:
		people.append({"who": null, "bad": i in where, "words": "", "state": "wait", "t": 0, "slip": null,
			"sheet": ["towna", "townc", "townb", "townd"][i % 4], "hat": ["", "boater", "", "flatcap", "headscarf", "", "bowler", "woolcap"].pick_random()})
		if i in where:
			people[i].words = pair[i - first] if i in [first, first + 1] else others.pop_front()

func _turnstile() -> Dictionary:
	timer("sx_without", 0)
	_due = 60
	if not await until(_all_through):
		return {}
	Audio.sfx("desk_bell")
	if not await wait(50):
		return {}
	return {"coins": 3 if stopped >= 4 else 2 if stopped == 3 else 1}

func _all_through() -> bool:
	if stopped >= EXCUSES:
		return not people.any(func(p): return p.state == "talk")
	return people.all(func(p): return p.state == "gone" or p.state == "on" and s_of(p.who) < 210.0)

func _people() -> void:
	_due -= 1
	for p in people:
		if p.state == "wait":
			if _due <= 0:
				_due = int(96.0 / n("walk", 46.0) * 60.0)
				p.who = figure("fare_%d" % figures.size(), p.sheet, at(612, 262), {"facing": -1})
				p.who.wear_hat(p.hat)
				p.state = "come"
			break
	for p in people:
		if p.who != null and is_instance_valid(p.who):
			_passenger(p)
	_hand()

func _passenger(p: Dictionary) -> void:
	var f: NPC = p.who
	var s := s_of(f)
	p.t = int(p.t) - 1
	match p.state:
		"come", "on":
			if s < 500.0 and p.slip == null and p.state == "come":
				p.slip = Slip.new()
				p.slip.ticket = not p.bad
				p.slip.position = Vector2(0, -66)
				f.add_child(p.slip)
				if p.bad:
					room.call_out(f, p.words, 3.4)
			if step(f, at(-30, 262), n("walk", 46.0)):
				_go(p)
			elif s > 300.0 and s_of(f) <= 300.0:
				Audio.sfx("ticket_punch", -10.0)
				_clicks += 1
				_arm.frame = _clicks
		"talk":
			if p.t <= 0:
				p.state = "on"
		"run":                       # he gets away at first, and then he remembers how old he is
			var fast: bool = p.t > 0
			if step(f, at(-30, 262), n("run", 150.0) if fast else n("tired", 50.0), "run" if fast else "walk"):
				_go(p)
			elif p.t == 0:
				Audio.sfx("whiff", -6.0)
				room.float_text(f.position + Vector2(0, -60), "...", UIKit.CREAM)
	if p.state == "talk" and p.slip != null:
		p.slip.ticket = true

func _go(p: Dictionary) -> void:
	p.state = "gone"
	_fade(p.who)
	p.who = null

## Whoever is within reach and has not been spoken to: the nearest of them.
func _hand() -> void:
	var best: Dictionary = {}
	for p in people:
		if p.state in ["come", "run"] and p.who != null and s_of(p.who) < 560.0 and absf(p.who.position.x - nico.position.x) < 40.0 and absf(p.who.position.y - nico.position.y) < 46.0:
			if best.is_empty() or absf(p.who.position.x - nico.position.x) < absf(best.who.position.x - nico.position.x):
				best = p
	if not is_same(best, _word):
		_word = best
		room.withdraw("fare")
		if not best.is_empty():
			room.offer("fare", short("sx_act_ticket"), short("sx_act_ticket"), best.who, func(): _stop_him(best), Vector2(44, 50))
	if struck_air() and not best.is_empty():
		_stop_him(best)

func _stop_him(p: Dictionary) -> void:
	if not p.state in ["come", "run"]:
		return
	var f: NPC = p.who
	f.facing = 1 if nico.position.x > f.position.x else -1
	var runs: bool = p.bad and p.state == "come" and people.filter(func(q): return q.bad and q.has("asked")).size() % 2 == 1
	p["asked"] = true
	if runs:
		p.state = "run"
		p.t = int(n("dash", 30.0))
		Audio.sfx("whoosh", -4.0)
		return
	p.state = "talk"
	p.t = 78
	pose(f, "talk")
	if not p.bad:
		room.call_out(f, str(words("gate", "here")), 1.6)
		Audio.sfx("deny", -8.0)
		return
	stopped += 1
	room.call_out(f, str(line.own().dodgers.dodge_beaten[(stopped - 1) % 4]), 1.7)
	room.float_text(f.position + Vector2(0, -78), "TICKET", UIKit.MUSTARD)
	Audio.sfx("coin", -6.0)
	timer("sx_without", stopped)

func clear() -> void:
	super()
	if not line.day():
		room.set_arena(ox, ox + LENGTH)

## What somebody holds up over his head: a ticket, or nothing at all with a question mark in it.
class Slip extends Node2D:
	var ticket := true:
		set(v):
			ticket = v
			queue_redraw()
	func _draw() -> void:
		if SpriteLib.draw_thing(self, "ticket_up", 0 if ticket else 1):
			return
		var r := Rect2(-11, -8, 22, 15)
		draw_rect(r.grow(1.5), CombatMarks.INK)
		draw_rect(r, Color(0.99, 0.95, 0.84) if ticket else Color(0.30, 0.24, 0.34))
		if ticket:
			draw_rect(Rect2(-11, -8, 5, 15), Color(0.80, 0.24, 0.22))
			for y in [-4, -1, 2]:
				draw_line(Vector2(-3, y), Vector2(8, y), Color(0.35, 0.28, 0.36), 1.2)
		else:
			draw_string(ThemeDB.fallback_font, Vector2(-11, 5), "?", HORIZONTAL_ALIGNMENT_CENTER, 22, 13, Color(1.0, 0.62, 0.45))
