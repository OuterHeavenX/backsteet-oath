extends CallKind
## CLEAR THE CORNER: they stand together at something of their own and have not seen him. The second group comes, one man more, as soon
## as one of the first is left. Whoever puts the man in the hat down first sees half the fight walk home.
##
## What they are busy with ("pastime" of the row) is there to be used once: `cards` a crate with eight dollars on it, to be thrown;
## `ball` a basketball that bowls people over; `lean` one blow and the whole row falls; `work` shovels; `queue` they stand in line,
## and a shoulder goes right through it.
## Form B, two corners: a group at each end of the street, and the one he leaves alone gets another man now and then.

var due: Array = []                  # the groups: how many men each
var g := -1                          # the last group that has come
var form_b := false
var _spots: Array = []               # where each group stands that is here from the start
var _woke: Array = []                # the groups that have seen him
var _waiting: Array = []             # who is still on his way: [sheet, side, opts]
var _gap := 0
var _t := 0
var _more := 0                       # form B: men who came to the lonely corner
var _more_t := 0
var _alone := 0                      # form B: how long nobody but the second group has been left
var _loud_first := true              # the bell: every loud one went down before the others
var _fall: Array = []                # `lean`: who falls next: [ticks, man]
var _balls: Array = []

func dress(_r: Node) -> void:
	var three := int(row.get("men", 3 + (1 if heat >= 3 else 0)))
	var groups := int(row.get("groups", 3 if heat >= 5 else 2))
	form_b = groups > 1 and row.get("x", []).size() > 1 and form() == "B"
	due = [three]
	for i in groups - 1:
		due.append(three + 1 if i == 0 else 3)
	_spots = [float(row.get("x", [row.at + n("far", 260.0)])[0])]
	if form_b:
		_spots.append(float(row.x[1]))
		_more_t = int(n("more_b", 1200.0))
	g = _spots.size() - 1
	for i in _spots.size():
		_busy(i, float(_spots[i]), crew(due[i]))
	EdgeMark.put(room, _where)

## A hot street has more men in it, not only harder ones: each of them has a little less in him.
func strength() -> Dictionary:
	var s := super.strength()
	s.hp_mult = float(s.hp_mult) * (1.0 - calls.num("crowd", "hot", 0.05) * heat)
	if due.size() > 2:               # the third group is there for the noise, not for another minute
		s.hp_mult *= n("third", 0.7)
	return s

func play() -> String:
	while alive():
		await get_tree().physics_frame
		if not alive():
			return "lost"
		var few := standing().size() + _waiting.size()
		if g + 1 < due.size() and few <= (2 if heat >= 7 else 1):
			g += 1
			_come(due[g])
		elif g + 1 >= due.size() and few == 0:
			return "won"
		if down() * 2 >= _all() and (g > 0 or due.size() == 1):
			tess("half")
		if g + 1 >= due.size() and few == 1:
			tess("last")
	return "lost"

func _all() -> int:
	var k := _more
	for m in due:
		k += int(m)
	return k

## They come from both sides, never more at once than the street holds.
func _come(count: int) -> void:
	var ids := crew(count)
	for i in ids.size():
		_waiting.append([ids[i], 1 if i % 2 == 0 else -1, {"group": g, "loud": i == mini(1, ids.size() - 1)}])

## Where they are, if they are not in the picture: "?" = they have not seen him yet.
func _where() -> Array:
	if standing().size() > 2 and not form_b and not _woke.is_empty():
		return []
	return standing().map(func(e): return [e.position.x, "?" if e.hold else "!"])

# ---------------------------------------------------------------- what they are doing when he comes
func _pastime() -> String:
	return str(row.get("pastime", ""))

func _busy(group: int, x: float, ids: Array) -> void:
	var what := _pastime()
	var loud := ids.size() - 1
	for i in ids.size():
		var a := TAU * i / ids.size() + 0.5
		var at := Vector2(x + cos(a) * 36.0, 270 + sin(a) * 24.0)
		var opts := {"group": group, "hold": true, "loud": i == loud}
		match what:
			"lean":
				at = Vector2(x + (i - (ids.size() - 1) * 0.5) * 19.0, 226)
			"queue":
				at = Vector2(x + (i - (ids.size() - 1) * 0.5) * 24.0, 246)
				opts["queue"] = true
			"work":
				opts["weapon"] = "shovel"
		var e := put(ids[i], at, opts)
		e.guard_chance *= 0.6            # a row of raised guards is a wall for somebody who only has his fists
		e.facing = 1 if e.position.x < x else -1
		e.set_meta("no", i)
		if what == "lean":
			e.facing = -1
			e.lean = -0.17
		elif what == "queue":
			e.facing = -1
			if int(calls.known(str(row.id))[0]) > 0:       # "It has brought folding chairs."
				AfterThing.put(room, "folding_seat", at + Vector2(7, -5), {"size": Vector2(22, 34)})
	match what:
		"cards":
			var crate := AfterStand.put(room, "crate", Vector2(x, 272), {"contents": {"cash": 8}})
			var cards := Cards.new()
			crate.add_child(cards)
		"ball":
			var ball := Ball.new()
			AfterStand.settle(ball, room, Vector2(x, 272), Vector2(16, 16), func(who): ball.off(who))
			ball.men = standing(group)
			_balls.append(ball)

## Small movements of people who think they are alone.
func _pass_time() -> void:
	for e in standing():
		if not e.hold or not e.state in ["idle", "walk"]:
			continue
		var i := int(e.get_meta("no", 0))
		var t := _t + i * 47
		match _pastime():
			"cards":                                       # one of them always thinks he has won
				var turn := (_t / 130) % 4
				e.scripted_anim = "victory" if turn == i and _t % 130 < 60 else ("talk" if t % 190 < 90 else "")
				if turn == i and _t % 130 == 4 and room.on_screen(e, 0.0):
					Audio.sfx("coin", -12.0)
			"work":                                        # they shovel nothing into nothing
				e.scripted_anim = "swing" if t % 84 < 30 else ""
				if t % 84 == 10 and room.on_screen(e, 0.0):
					Audio.sfx("clack", -14.0)
			"queue":                                       # the one at the back looks past the others
				e.scripted_anim = "talk" if i > 0 and t % 260 < 70 else ("stand" if e.has_pose("stand") else "")
			"lean":
				e.scripted_anim = ""
			_:
				e.scripted_anim = "talk" if t % 200 < 100 else ""

func _wake(group: int) -> void:
	if group in _woke:
		return
	_woke.append(group)
	for e in standing(group):
		if e.hold:
			e.scripted_anim = ""
		e.lean = 0.0
	notice(group)
	for b in _balls:
		if is_instance_valid(b):
			b.drop(group)
	shout()

## The first blow at one of them, and the row falls over, one after the other.
func _dominoes(group: int, first: Enemy) -> void:
	var rest := standing(group).filter(func(e): return e != first and absf(e.position.x - first.position.x) < 90.0)
	rest.sort_custom(func(a, b): return absf(a.position.x - first.position.x) < absf(b.position.x - first.position.x))
	for i in rest.size():
		_fall.append([6 + i * 7, rest[i], signf(rest[i].position.x - first.position.x)])

func _dominoes_fall() -> void:
	for f in _fall:
		f[0] -= 1
		if f[0] == 0 and is_instance_valid(f[1]) and not f[1].dead:
			f[1].receive_hit(room.hazard_actor, {"power": 0.0, "kb": 30.0, "launch": 90.0, "knockdown": true, "hitstun": 20, "sfx": "wood_knock", "hitstop": 2},
				f[1].max_hp * 0.12 / f[1].defense_factor(), int(f[2]) if f[2] != 0.0 else 1)
	_fall = _fall.filter(func(f): return f[0] > 0)

func tick() -> void:
	_t += 1
	_pass_time()
	_dominoes_fall()
	var near := n("notice_near", 48.0) if _pastime() in ["lean", "queue"] else n("notice", 150.0)
	for i in _spots.size():
		if i in _woke:
			continue
		var here := standing(i)
		var hit := here.filter(func(e): return not e.hold)
		if not hit.is_empty() or here.size() < due[i] and i == 0 or here.any(func(e): return absf(e.position.x - nico.position.x) < near and absf(e.position.y - nico.position.y) < 90.0):
			if _pastime() == "lean":
				for m in men:
					if is_instance_valid(m) and int(m.get_meta("group", 0)) == i and not m.hold and _fall.is_empty():
						_dominoes(i, m)
			_wake(i)
		elif i == 0 and _t > int(n("busy", 300.0)):          # whoever waits is found
			_wake(i)
		elif i > 0:
			_alone = _alone + 1 if standing(0).is_empty() else 0
			if _alone > int(n("busy", 300.0)) * 2:
				_wake(i)
			_more_t -= 1
			if _more_t <= 0 and _more < 2:
				_more_t = int(n("more_b", 1200.0))
				_more += 1
				var side := 1 if float(_spots[i]) > room.width * 0.5 else -1
				var e := put(one("B"), Vector2(float(_spots[i]) + side * 60.0, 280), {"group": i, "hold": true})
				e.set_meta("no", here.size())
	_gap -= 1
	if not _waiting.is_empty() and _gap <= 0 and standing().size() < maxi(most(), 3):
		var w: Array = _waiting.pop_front()
		send(w[0], w[1], w[2]).guard_chance *= 0.6
		_gap = 24

func hearts() -> void:
	for e in men:
		if is_instance_valid(e) and (e.dead or e.counted) and not e.get_meta("loud", false) and not e.has_meta("fell"):
			e.set_meta("fell", true)
			if men.any(func(m): return is_instance_valid(m) and m.get_meta("loud", false) and not (m.dead or m.counted) and m.get_meta("group") == e.get_meta("group")):
				_loud_first = false
	super.hearts()

func after(won: bool) -> void:
	if won and str(row.id) == "nc_fr_dog":       # "The dog thinks it was him. Nobody tell him."
		Audio.sfx("dog_bark", -4.0)

func share() -> float:
	return float(down()) / _all()

func care() -> Array:
	return [short("call bell loud"), 1 if _loud_first else 0]

func counter() -> Array:
	return [short("call count corner", down()).replace("{all}", str(_all())), ""]

# ---------------------------------------------------------------- the things they are busy with
## Three hands of cards and a small pile of coins on top of a crate.
class Cards extends Node2D:
	## The night over a street darkens what is painted, but not the people: what they have in their hands is seen as well as they are.
	static func as_seen(k: float = 1.0) -> Color:
		var up := lerpf(1.0, 1.0 / clampf(SpriteLib.daylight.r, 0.5, 1.0), k)
		return Color(up, up, up)

	var _day := Color.WHITE
	func _process(_dt: float) -> void:
		if SpriteLib.daylight != _day:
			_day = SpriteLib.daylight
			queue_redraw()

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "crate_cards", 0, Vector2.ZERO, as_seen()):
			return
		for c in [[-9, -24, -0.3], [-3, -27, 0.15], [5, -23, 0.4], [9, -26, -0.1]]:
			draw_set_transform(Vector2(c[0], c[1]), c[2], Vector2(1.0, 0.6))
			draw_rect(Rect2(-3, -4, 6, 8), Color("1a1226"))
			draw_rect(Rect2(-2.4, -3.4, 4.8, 6.8), Color("f4ead6"))
			draw_rect(Rect2(-0.8, -1.2, 1.6, 2.4), Color("b8323a"))
		draw_set_transform(Vector2.ZERO)
		for i in 3:
			draw_circle(Vector2(1, -24 - i * 1.4), 2.4, Color("1a1226"))
			draw_circle(Vector2(1, -24.4 - i * 1.4), 1.9, Color("e8b84a"))

## A basketball. While they play it goes from hand to hand; later any blow sends it down the lane, and it bowls people over.
class Ball extends AfterThing:
	const Painted := preload("res://scripts/act4/stall_things.gd")
	const SPEED := 300.0
	var men: Array = []
	var v := 0.0
	var vz := 0.0
	var _turn := 0.0
	var _hits: Array = []
	var _i := 0

	func drop(group: int) -> void:
		if men.any(func(m): return is_instance_valid(m) and int(m.get_meta("group", 0)) == group):
			men = []
			vz = 60.0

	func off(who: Node) -> void:
		men = []
		_hits = [who]
		v = SPEED * (1.0 if position.x >= who.position.x else -1.0)
		vz = 90.0
		Audio.sfx("ball_thud")

	func tick() -> void:
		_t += 1.0
		men = men.filter(func(m): return is_instance_valid(m) and not m.dead and m.hold)
		if not men.is_empty():
			# four bounces with one of them, then it goes to the next
			var k := int(_t) % 150
			var a: Actor = men[_i % men.size()]
			var b: Actor = men[(_i + 1) % men.size()]
			var from := a.position + Vector2(a.facing * 12.0, 2.0)
			_turn += 0.05 if k < 110 else -0.2   # from the fingertips; a pass spins backwards
			if k < 110:
				position = from
				lift = absf(cos(k * PI / 27.5)) * 20.0
				a.scripted_anim = "talk"
				if k % 27 == 13:
					Audio.sfx("ball_thud", -16.0)
			else:
				var p := (k - 110) / 40.0
				position = from.lerp(b.position + Vector2(b.facing * 12.0, 2.0), p)
				lift = 24.0 + sin(p * PI) * 26.0
				if k == 149:
					_i += 1
			queue_redraw()
			return
		lift = maxf(lift + vz / 60.0, 0.0)
		vz -= 9.0
		if lift <= 0.0 and vz < 0.0:
			if vz < -50.0:
				Audio.sfx("ball_thud", -10.0)
			vz = -vz * 0.62 if vz < -40.0 else 0.0
		if v != 0.0:
			_turn += v / 60.0 / 6.5              # it rolls as far as it goes
			position.x += v / 60.0
			if position.x < room.edge_west() + 10.0 or position.x > room.edge_east() - 10.0:
				v = -v * 0.6
				position.x = clampf(position.x, room.edge_west() + 10.0, room.edge_east() - 10.0)
				_hits = []
			if absf(v) > 120.0:
				for e in room.actors.duplicate():
					if e is Enemy and e.team == Actor.TEAM_ENEMY and not e in _hits and e.is_hittable() and absf(e.position.x - position.x) < 15.0 and absf(e.position.y - position.y) < 13.0:
						_hits.append(e)
						e.receive_hit(room.hazard_actor, {"power": 0.0, "kb": 150.0, "launch": 150.0, "knockdown": true, "hitstun": 26, "sfx": "ball_thud", "hitstop": 4},
							e.max_hp * 0.2 / e.defense_factor(), 1 if v > 0.0 else -1)
						if _hits.size() >= 3:
							v *= -0.3
			v = move_toward(v, 0.0, 1.6 if lift > 0.0 else 3.0)
		queue_redraw()

	func _draw() -> void:
		draw_set_transform(Vector2(0, 0), 0.0, Vector2(1.0, 0.35))
		draw_circle(Vector2.ZERO, 5.5, Color(0, 0, 0, 0.35))
		draw_set_transform(Vector2.ZERO)
		var seam := posmod(roundi(_turn / TAU * 8.0), 8)
		if Painted.Ink.draw(self, "street_ball", seam, Vector2(0, -lift), 0.6):
			SpriteLib.draw_thing(self, "street_ball", seam, Vector2(0, -lift), Cards.as_seen(0.9))
			return
		draw_set_transform(Vector2(0, -6.0 - lift), _turn)
		draw_circle(Vector2.ZERO, 6.6, Color("1a1226"))
		draw_circle(Vector2.ZERO, 5.6, Color("d9732e"))
		draw_arc(Vector2.ZERO, 3.6, 0.6, 2.5, 8, Color("7a3416"), 1.0)
		draw_line(Vector2(-5.4, 0), Vector2(5.4, 0), Color("7a3416"), 1.0)
		draw_line(Vector2(0, -5.4), Vector2(0, 5.4), Color("7a3416"), 1.0)
		draw_set_transform(Vector2.ZERO)
