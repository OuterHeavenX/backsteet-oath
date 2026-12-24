extends LaneKind
## SEE ME HOME: somebody walks to his door, from lamp to lamp. Nobody touches him in a pool of light, and there he waits by himself until the
## dark stretch before him is empty; ACTION says WAIT HERE and COME ON. One of every group goes for him instead of for Nico: a hand on
## his sleeve costs a nerve, and he jumps back. No nerves left and he takes the bus.
##
## Row: path, sheet, hat, trait (what is special about this one), says = {start touch wait go lost home far and the trait's own};
## groups = [[room, x, men]] where the design wants them (otherwise the widest dark stretches), stands = ticks he waits at first,
## stops = [room, [x ..]] for the one who measures, joints = [x ..] for the one who fears the gaps, nerves, free = how long nobody touches
## him after a hand on his sleeve.

const LANE := 280.0

var who: NPC
var nerves := 5
var pools: Array = []                # {x, zone, light, on}
var _all := 5
var _groups: Array = []
var _told := false                   # WAIT HERE
var _go := 0                         # COME ON: so many ticks he goes on whatever stands there
var _free := 0                       # nobody touches him for a moment
var _hop := 0
var _hop_dir := 1
var _stands := 0
var _word := ""
var _doing := "COMING"
var _lonely := 0
var _busy := 0                       # the trait keeps him where he is
var _walked := 0.0
var _back := 0                       # cold feet
var _next := 0                       # the next mark, joint, post
var _arm := 0
var _swing := 240
var _dark_from := INF                # form B: from here to there it is dark, and he walks only beside Nico
var _dark_to := INF
var _waits := 0                      # ticks he stands and waits for Nico although nobody is left
var _behind: Dictionary = {}         # group -> ticks until two more come from behind

func also() -> String:
	return "BF"

func trait_is(t: String) -> bool:
	return str(row.get("trait", "")) == t

func dress(_r: Node) -> void:
	if _groups.is_empty():
		_all = int(row.get("nerves", n("nerves")))
		nerves = _all
		_groups = _where()
		_stands = int(row.get("stands", 60))
	var x := float(path()[0][1]) if leg == 0 else from_x() + dir() * 14.0
	who = room.spawn_npc("walker", str(row.sheet), Vector2(x, LANE), {"mode": "home", "on_job": true, "talk": false, "facing": dir()})
	if str(row.get("hat", "")) != "":
		who.wear_hat(str(row.hat))
	if trait_is("odette"):
		who.equip_weapon("umbrella")
	var s := Night.strings(room)
	if s != null:
		s.strength(0.0)              # only the pools are safe, and one has to see which light is meant
	pools = []
	for p in street().get("pools", []):
		if (float(p) - from_x()) * dir() > -90.0 and (to_x() - float(p)) * dir() > -90.0:
			var z := mark(Vector2(float(p), LANE), n("safe"), 28.0, 0.25)
			pools.append({"x": float(p), "zone": z, "light": lamp(z.position, 92.0, 0.42), "on": true})
	if last_leg():
		mark(Vector2(to_x(), 240), 30.0, 11.0, 0.7)      # his door
	for i in _groups.size():
		if _groups[i][0] == path()[leg][0]:
			crowd(i, float(_groups[i][1]), int(_groups[i][2]) + (1 if heat >= 3 else 0))
	for e in standing():
		e.set_meta("fetch", not standing(int(e.get_meta("group"))).any(func(m): return m.get_meta("fetch", false)))
	_told = false
	_word = ""
	_waits = 0
	_dark_to = _dark_from            # the lamp that went out hangs in the last street

## Two, two and three of them in the widest dark stretches of the way, in the order he comes to them.
func _where() -> Array:
	if row.has("groups"):
		return row.groups
	var gaps: Array = []             # [how wide, along the way, room, x]
	var before := 0.0
	for p in path():
		var a := minf(float(p[1]), float(p[2]))
		var b := maxf(float(p[1]), float(p[2]))
		var at: Array = calls.own().streets.get(str(p[0]), {}).get("pools", []).filter(func(q): return q > a and q < b).map(func(q): return float(q))
		at.push_front(a)
		at.append(b)
		for i in at.size() - 1:
			var mid := (float(at[i]) + float(at[i + 1])) * 0.5
			var far := before + absf(mid - float(p[1]))
			if far > 200.0:
				gaps.append([float(at[i + 1]) - float(at[i]), far, str(p[0]), mid])
		before += b - a
	gaps.sort_custom(func(u, v): return u[0] > v[0])
	var got: Array = []
	for apart in [n("apart"), 300.0, 200.0, 100.0]:
		for g in gaps:
			if got.size() < 3 and not g in got and got.all(func(o): return absf(o[1] - g[1]) >= apart):
				got.append(g)
	got.sort_custom(func(u, v): return u[1] < v[1])
	var res: Array = []
	for i in got.size():
		res.append([got[i][2], got[i][3], 3 if i == 2 else 2])
	return res

# ---------------------------------------------------------------- the light
func pool_at(x: float) -> Dictionary:
	for p in pools:
		if p.on and absf(p.x - x) <= n("safe"):
			return p
	return {}

## Does somebody stand between him and the next light?
func _way_free() -> bool:
	var to := to_x()
	for p in pools:
		if p.on and (p.x - who.position.x) * dir() > n("safe") and (to - p.x) * dir() > 0.0:
			to = p.x
	return not standing().any(func(e): return (e.position.x - who.position.x) * dir() > -40.0 and (to - e.position.x) * dir() > -40.0)

## Form B, the short cut: halfway a lamp goes out as he comes near.
func _short_cut() -> void:
	if form() != "B" or _dark_from != INF or trait_is("asleep") or along(who.position.x) < length() * 0.45:
		return
	for p in pools:
		if p.on and (p.x - who.position.x) * dir() > 60.0 and (p.x - who.position.x) * dir() < 190.0:
			p.on = false
			p.zone.visible = false
			p.light["energy"] = 0.0
			_dark_from = p.x - dir() * 130.0
			_dark_to = p.x + dir() * 130.0
			Audio.sfx("lamp_off")
			room.call_out(who, short("call walk out"), 1.8)
			return

func _in_the_dark() -> bool:
	return _dark_from != INF and (who.position.x - _dark_from) * dir() > 0.0 and (_dark_to - who.position.x) * dir() > 0.0

# ---------------------------------------------------------------- the men
func _men() -> void:
	for g in _groups.size():
		if not roused(g) and standing(g).any(func(e): return not e.hold or absf(e.position.x - nico.position.x) < 150.0 or absf(e.position.x - who.position.x) < 120.0):
			rouse(g)
		if roused(g) and not _behind.has(g) and g < _groups.size() - 1 and standing(g).is_empty() and not trait_is("asleep"):
			_behind[g] = 200         # two more have heard it and come after them
		elif int(_behind.get(g, 0)) > 0:
			_behind[g] -= 1
			if _behind[g] == 0:
				for i in int(n("behind_men")):
					var e := send(one("BF"[i % 2]), -dir(), {"group": 10 + g})
					e.set_meta("fetch", i == 0)
					if i == 0:
						later(50, e, short("call walk behind"))
	for e in awake():
		if int(e.get_meta("flee", 0)) > 0:
			_flee(e)
		elif trait_is("corpse") and not e.has_meta("seen") and e.position.distance_to(who.position) < 62.0:
			_fright(e)
		elif e.get_meta("fetch", false):
			_fetch(e)

func _fetch(e: Enemy) -> void:
	if e.seek_spot == Vector2.INF and e.has_meta("going"):      # somebody has hit him: for a while he has other things to do
		e.remove_meta("going")
		e.set_meta("mad", 260)
	var mad := int(e.get_meta("mad", 0))
	if mad > 0:
		e.set_meta("mad", mad - 1 if e.position.distance_to(nico.position) > 90.0 or mad > 1 else 1)
		return
	if not e.state in ["idle", "walk"] or nerves <= 0:
		return
	e.set_meta("going", true)
	var side := 1.0 if e.position.x > who.position.x else -1.0
	var p := pool_at(who.position.x)
	if not p.is_empty() or _free > 0:
		var edge: float = p.x + side * (n("safe") + 16.0) if not p.is_empty() else who.position.x + side * 80.0
		e.seek_spot = Vector2(edge, who.position.y)
		if not p.is_empty() and e.position.distance_to(e.seek_spot) < 12.0:
			e.facing = int(-side)
			var bored := int(e.get_meta("bored", 0)) + 1
			e.set_meta("bored", bored % 300)
			if bored == 60:
				room.call_out(e, short("call walk light %d" % (1 + randi() % 3)), 1.6)
			elif bored >= 300:           # he has waited long enough: then the other one
				e.remove_meta("going")
				e.set_meta("mad", 600)
				e.seek_spot = Vector2.INF
				room.call_out(e, short("call walk bored"), 1.6)
		return
	e.seek_spot = who.position
	if e.position.distance_to(who.position) < n("touch"):
		_touch(e)

func _touch(e: Enemy) -> void:
	nerves -= 1
	_free = int(row.get("free", n("free")))
	_told = false
	Audio.sfx("whiff", -4.0)
	room.shake(2)
	room.float_text(who.position + Vector2(0, -62), short("call count " + ("odette" if trait_is("odette") else "walk"), nerves), Color(1.0, 0.75, 0.45))
	room.call_out(e, short("call walk boo %d" % (1 + randi() % 4)) if not row.has("gang") else says("hands"), 1.2)
	later(34, who, says("touch"))
	tess("nerve")
	match str(row.get("trait", "")):
		"asleep":
			_busy = 60               # he turns over
		"odette":
			_swing = mini(_swing, 20)
		"big":
			_quake()
		_:
			_hop = 22
			_hop_dir = 1 if who.position.x > e.position.x else -1

## Little Ed jumps when he is frightened, and everybody near him falls over.
func _quake() -> void:
	who.vz = 130.0
	who.z = 1.0
	Audio.sfx("slam")
	room.shake(8)
	for m in standing():
		if m.position.distance_to(who.position) < 66.0:
			m.take_damage_and_react(who, {"knockdown": true, "kb": 90, "launch": 130}, m.max_hp * 0.10, 1 if m.position.x > who.position.x else -1, true)

func _fright(e: Enemy) -> void:
	e.set_meta("seen", true)
	e.set_meta("flee", 120)
	e._release_token()
	room.call_out(e, says("fright"), 1.4)
	later(40, who, says("argh"))
	Audio.sfx("whiff", -6.0)

func _flee(e: Enemy) -> void:
	var t := int(e.get_meta("flee")) - 1
	e.set_meta("flee", t)
	var away := 1.0 if e.position.x > who.position.x else -1.0
	e.seek_spot = Vector2(clampf(e.position.x + away * 90.0, 20.0, room.width - 20.0), e.position.y) if t > 0 else Vector2.INF

# ---------------------------------------------------------------- his own way
func _offers() -> void:
	var w := "wait"
	if trait_is("gaps") and _busy > 0:
		w = "arm"
	elif _back > 0:
		w = "other"
	elif _told or _doing == "WAITING":
		w = "go"
	if nerves <= 0 or who.position.distance_to(nico.position) > 64.0:
		w = ""
	if w == _word:
		return
	_word = w
	room.withdraw("walker")
	if w != "":
		room.offer("walker", short("call act walk " + w), short("call act walk " + w), who, _asked, Vector2(66, 40))

func _asked() -> void:
	Audio.sfx("ui_confirm", -8.0)
	match _word:
		"arm":
			_arm = 1
		"other":
			_turn_round()
		"go":
			_told = false
			_go = 200
			room.call_out(who, says("go"), 1.4)
		"wait":
			room.call_out(who, says("wait"), 1.4)
			_told = not trait_is("asleep")
	_word = ""

func _turn_round() -> void:
	_back = 0
	_walked = 0.0
	room.call_out(who, says("again"), 1.4)

## What keeps this one on the spot or sends him elsewhere; true = he does not walk on in this tick.
func _own_way() -> bool:
	var ahead := (nico.position.x - who.position.x) * dir()
	var near := who.position.distance_to(nico.position)
	match str(row.get("trait", "")):
		"asleep":
			if _busy > 0:
				_busy -= 1
				if _busy % 28 == 0:
					who.facing = -who.facing
				return true
			if _walked > 420.0:          # a crossing: he looks both ways, as he does every morning
				_walked = 0.0
				_busy = 90
				later(20, who, says("sleep"))
		"coldfeet":
			if _back > 0:
				_back -= 1
				_step(-dir(), 34.0)
				if near < 40.0 and _back < 130:       # he walks into Nico, and that settles it
					_turn_round()
				elif _back == 0:
					_turn_round()
				return true
			if _walked > 320.0 and length() - along(who.position.x) > 260.0 and _way_free() and not last_steps():
				_back = 170
				room.call_out(who, says("cold"), 1.9)
				return true
		"measures":
			if _busy > 0:
				_busy -= 1
				who.scripted_anim = "look_up" if _busy > 0 else ""
				return true
			var at: Array = row.get("stops", ["", []])
			if at[0] == room.room_id and _next < at[1].size() and (who.position.x - float(at[1][_next])) * dir() >= 0.0:
				_next += 1
				_busy = 100
				room.call_out(who, says("measure"), 1.6)
				return true
		"gaps":
			return _at_the_gap(near)
		"big":
			var foe := nearest(awake(), who.position)
			if foe != null and foe.position.distance_to(who.position) < 230.0:
				var side := 1.0 if nico.position.x > foe.position.x else -1.0
				var spot := nico.position.x + side * 36.0
				_doing = "HIDING"
				if absf(spot - who.position.x) > 8.0:
					_step(signf(spot - who.position.x), 78.0)
				else:
					who.vel = Vector2.ZERO
					who.facing = int(-side)
				if randi() % 300 == 0:
					room.call_out(who, says("hide"), 1.4)
				return true
			var post := int(41.0 * along(who.position.x) / length())
			if post > _next and leg > 0 and post % 3 == 2:
				room.call_out(who, "%s..." % [post], 1.0)
			_next = maxi(_next, post)
		"odette":
			_swing -= 1
			var foe := nearest(standing(), who.position)
			if _swing <= 0 and foe != null and foe.position.distance_to(who.position) < 46.0 and foe.state in ["idle", "walk", "attack"]:
				_umbrella(foe)
			if _swing > 335:
				return true
	return ahead < -9999.0

func last_steps() -> bool:
	return last_leg() and (to_x() - who.position.x) * dir() < 250.0

## A lady of eighty-one has an umbrella, and a gentleman's sleeve is in reach.
func _umbrella(foe: Enemy) -> void:
	_swing = 360
	var side := 1 if foe.position.x > who.position.x else -1
	who.facing = side
	who.scripted_anim = "swing"
	later(1, who, says("crossing"))
	Audio.sfx("weapon_hit_blunt")
	foe.take_damage_and_react(who, {"knockdown": true, "kb": 110, "launch": 120}, foe.max_hp * 0.25, side, true)

## The joints of the bridge: over the first one he needs an arm; at the second one Nico had better not look.
func _at_the_gap(near: float) -> bool:
	var at: Array = row.get("joints", [])
	if _next >= at.size():
		return false
	var d := (float(at[_next]) - who.position.x) * dir()
	if d > 34.0:
		return false
	if d < -40.0:
		room.call_out(who, says("over"), 1.8)
		_next += 1
		_arm = 0
		_busy = 0
		return false
	if _arm > 0:
		if _next == 0 and near > 74.0 and _busy < 900:      # nobody at his side: he waits for the arm, but not all night
			_busy += 1
			_doing = "BESIDE ME"
			who.vel = Vector2.ZERO
			return true
		_step(dir(), 34.0 if _next == 0 else 44.0)
		return true
	if _busy == 0:
		room.call_out(who, says("gap"), 2.0)
	_busy += 1
	_doing = "THE GAP"
	who.scripted_anim = "cower" if _busy % 200 > 60 else ""
	var away := nico.facing == (1 if nico.position.x > who.position.x else -1)
	if (_next == 0 and near < 46.0 and _busy > 90) or (_next > 0 and _busy > 60 and (away or _busy > 200)) or _busy > 900:
		_arm = 1
		who.scripted_anim = ""
	return true

func _step(way: float, pace: float) -> void:
	who.vel = Vector2(way * pace, clampf(LANE - who.position.y, -20.0, 20.0))
	who.facing = 1 if way > 0.0 else -1

func _walk() -> void:
	_doing = "COMING"
	if _swing < 345 and who.scripted_anim == "swing":
		who.scripted_anim = ""
	if _hop > 0:
		_hop -= 1
		who.vel = Vector2(_hop_dir * 170.0, 0)
		who.facing = -_hop_dir
		return
	if _stands > 0:
		_stands -= 1
		who.vel = Vector2.ZERO
		return
	if _own_way():
		if not (_back > 0 or _arm > 0 or _doing == "HIDING"):
			who.vel = Vector2.ZERO
		return
	_go = maxi(0, _go - 1)
	var left := (to_x() - who.position.x) * dir()
	var ahead := (who.position.x - nico.position.x) * dir()
	var foes := standing()
	var pace := n("asleep", 34.0) if trait_is("asleep") else n("speed")
	var stop := left < 4.0
	if not trait_is("asleep") and not stop:
		if _told:
			stop = true
		elif _in_the_dark():
			stop = absf(ahead) > 100.0
			if stop:
				_doing = "BESIDE ME"
		elif not foes.is_empty() and _go <= 0:
			var lit := not pool_at(who.position.x).is_empty()
			var close := foes.any(func(e): return absf(e.position.x - who.position.x) < 110.0)
			var alone := ahead < -n("behind") and awake().any(func(e): return absf(e.position.x - who.position.x) < 220.0)
			stop = ahead > 170.0 or alone or close or (lit and not _way_free())
	_waits = _waits + 1 if stop and left >= 4.0 and foes.is_empty() else 0
	if _waits > int(n("alone", 1200.0)):      # the street is empty, and nobody says COME ON: he has understood it himself
		_waits = 0
		_told = false
		_dark_to = _dark_from
		stop = false
		room.call_out(who, says("go"), 1.4)
	if stop:
		if _doing != "BESIDE ME":
			_doing = "WAITING" if left >= 4.0 else "THERE"
		who.vel = Vector2.ZERO
		if nico.position.distance_to(who.position) < 90.0 and not trait_is("asleep"):
			who.facing = 1 if nico.position.x > who.position.x else -1
		return
	if foes.is_empty() and left > 40.0 and not trait_is("asleep"):
		pace *= 1.35                 # nobody is there any more: he can step out
	_walked += pace / 60.0
	_step(dir(), pace)

# ---------------------------------------------------------------- the call
func tick() -> void:
	common()
	if who == null or not is_instance_valid(who):
		return
	_free = maxi(0, _free - 1)
	if nerves > 0:
		_walk()
		_men()
		_short_cut()
		way()
	_offers()
	if said.has("start") and last_steps() and standing().is_empty():
		tess("last")
	elif along(who.position.x) > 120.0:
		tess("start")

func play() -> String:
	later(40, who, says("start"))
	while alive():
		await get_tree().physics_frame
		if not alive():
			return "lost"
		if calls.state != "call" or get_tree().paused:
			continue
		if nerves <= 0:
			await _runs_off()
			return "lost"
		var left := (to_x() - who.position.x) * dir()
		if last_leg() and left < 14.0:
			return "won"
		if not last_leg() and left < 50.0:
			_lonely = _lonely + 1 if awake().is_empty() else 0      # as long as Nico has his hands full behind him, nobody counts the minutes
			if (to_x() - nico.position.x) * dir() < 100.0 and at_peace():
				_lonely = 0
				if not await next_street():
					return "lost"
			elif _lonely == 240 and awake().is_empty():
				room.call_out(who, says("far"), 1.8)
			elif _lonely > 1800 and standing().is_empty():     # nobody comes along: he has gone on alone
				room.call_out(who, says("lost"), 1.8)
				await wait(60)
				return "lost"
	return "lost"

func _runs_off() -> void:
	room.withdraw("walker")
	room.call_out(who, says("lost"), 2.0)
	who.scripted_anim = ""
	for t in 110:
		if not alive() or not is_instance_valid(who):
			return
		who.vel = Vector2(-dir() * 150.0, 0)
		who.facing = -dir()
		await get_tree().physics_frame

func care() -> Array:
	return [short("call bell " + ("odette" if trait_is("odette") else "walk")), 1 if nerves == _all else 0]

func counter() -> Array:
	var dots := "●".repeat(maxi(nerves, 0)) + "○".repeat(_all - maxi(nerves, 0))
	var head := short("call hud " + ("odette" if trait_is("odette") else "walk")) + "  " + dots
	if trait_is("asleep"):
		return [head, short("call walk asleep")]
	if not pool_at(who.position.x).is_empty() and _doing == "WAITING":
		return [head, short("call walk lamp")]
	return [head, short("call walk " + _doing.to_lower())]

func share() -> float:
	return clampf(along(who.position.x) / length(), 0.0, 1.0) if is_instance_valid(who) else 0.0

func after(won: bool) -> void:
	if not won or not is_instance_valid(who):
		return
	who.vel = Vector2.ZERO
	who.scripted_anim = ""
	who.facing = 1 if nico.position.x > who.position.x else -1
	room.call_out(who, says("home"), 1.8)
	await wait(108)                      # (the sheet would cut what he says in two)

func clear() -> void:
	super.clear()
	room.withdraw("walker")
	for p in pools:
		no_lamp(p.light)
	if is_instance_valid(who):
		room.remove_npc(who)
