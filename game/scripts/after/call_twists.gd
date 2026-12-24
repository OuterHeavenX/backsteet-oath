class_name CallTwists
extends RefCounted
## What is different tonight (own.twists in data/after/calls.json; 1_calls.md 6.10): the board deals it, the card says it, and here it is
## played over whatever kind of call runs, never in the way of its rules. Also here: the friend who comes at heat 5 or when the brass
## whistle blows, and Brenda the tuna.
##
##   rain      whoever is knocked down slides further, and nobody stops at once
##   tess      she comes along with her bat; four things to throw lie about
##   sleepers  a baby is asleep: throwing and breaking is noise, a window lights up each time, the fifth wakes it and the kind's bell is gone
##   shy       one of them stands aside, both hands before his face; left alone he goes home and leaves something
##   big       one of them is a head taller
##   window    five hits in a row, and somebody throws something useful
##   friend    somebody from the district fights along
##   street    the ground itself (own.hazards): it harms both teams
##
## calls.gd makes one for every call: dress(room, first) in every street, tick() in the fight, over(won), clear().

const THROWS := ["baseball", "bottle", "brick", "baseball"]

var calls: AfterPart
var kind: CallKind
var room: Node
var clock := 0                       # ticks of the fight in this call
var noises := 0
var awake := false                   # the baby
var panes: Panes = null
var shy: Enemy = null
var friends: Array = []              # who fights along now: [actor, who]
var hits := 0
var big_done := false
var _noise_rest := 0
var _hit_t := 0
var _gift_rest := 0
var _gifts := 0
var _friend_t := 0
var _heat_friend := false
var _says: Array = []                # [tick, actor, words]
var _broken := 0
var _next := 0                       # the street: when it does it again
var _side := 0
var _row := -1
var _tide: Node2D = null
var _fish: Fish = null
var _shy_home := false               # he was left alone in a street before this one: he has gone home, and what he leaves is still due
var _along := 0                      # a call goes on in the next street: so many ticks the friend still has
var _slip := Vector2.ZERO
var _slip_t := 0
var _speed := Vector2.ZERO
var _over := false

func has(id: String) -> bool:
	return kind != null and kind.twist(id)

func n(key: String, fallback: float) -> float:
	return calls.num("twist", key, fallback)

var nico: Player:
	get: return room.player if room != null and is_instance_valid(room) else null

# ---------------------------------------------------------------- the street is dressed
func dress(r: Node, first: bool) -> void:
	room = r
	panes = null
	_shy_home = _shy_home or (not first and shy != null)
	shy = null
	_along = _friend_t if not first and not friends.is_empty() else 0
	friends = []
	_says = []
	_tide = null
	_fish = null
	_next = clock + 260
	room.trick.connect(_on_trick)
	room.nico_hit.connect(func(_a, _r, _f, _b): hits = 0)
	_broken = _broken_things()
	if has("rain") and room.rain == null:
		room.rain = RainLayer.new()
		room.rain.room = room
		room.overlay.add_child(room.rain)
	if has("tess"):
		calls.bat(room, true, room.clamp_ground(nico.position + Vector2(-34, 8)))
		for i in THROWS.size():
			room.spawn_weapon_pickup(THROWS[i], Vector2(nico.position.x + 60.0 + 95.0 * i, 300.0 if i % 2 == 0 else 246.0), 0, 0.0)
	if has("sleepers") or has("window"):
		_open_panes()
	if has("shy") and first:
		_put_shy()
	if first and GameState.has_prize("tuna") and str(kind.row.kind) != "odd" and nico.held != "tuna":
		room.spawn_weapon_pickup("tuna", nico.position + Vector2(34, 12), 0, 0.0)
	if has("street"):
		_street_begins()

## What of this may be seen and heard, for the curtain (core/ahead.gd): whoever may come later is unpacked while the screen is black, and
## not in the middle of the fight.
func ahead() -> Array:
	var res: Array = []
	if has("friend") or kind.heat >= int(calls.num("heat", "friend_at", 5.0)) or _whistle_left():
		for id in _friend_row().get("ally", []):
			res.append("foe:" + str(id) if Content.enemies.bosses.has(id) else "who:" + str(id))
		res.append_array(["sfx:bus_door", "sfx:whistle"])
	if has("rain"):
		res.append("fx:splash")
	if has("tess"):
		res.append_array(THROWS.map(func(w): return "weapon:" + w))
	if has("window"):
		res.append_array(["weapon:broom", "weapon:bottle"])
	if has("window") or has("sleepers"):
		res.append("sfx:windows_on")
		var streets: Array = [str(kind.row.get("room", ""))] + kind.row.get("route", []).map(func(q): return str(q[0]))
		for id in Panes.HOMES:
			if id.trim_prefix("pane_") in streets:
				res.append("thing:" + id)
	if GameState.has_prize("tuna"):
		res.append_array(["weapon:tuna", "sfx:tuna_slap"])
	if has("street"):
		var h := _hazard()
		res.append_array(["fx:splash", "sfx:splash", "sfx:whoosh", "sfx:jet_shimmer", "sfx:" + str(h.get("cue", "whoosh"))])
		if h.has("look"):
			for side in ["right", "left"]:       # (the name of what drives is not that of its picture)
				res.append("thing:" + str(Rider.RIDES[h.look][side]))
	return res

## The first big one of the call: call_kind.gd asks for one H in its crew, and here he gets his size.
func known(e: Enemy) -> void:
	if has("big") and not big_done and (e.arche_id == "heavy" or kind.men.size() >= 4):
		_make_big(e)

func _make_big(e: Enemy) -> void:
	big_done = true
	e.max_hp = int(e.max_hp * n("big_hp", 1.6))
	e.hp = e.max_hp
	e.scale = Vector2(1.14, 1.14)

# ---------------------------------------------------------------- every tick
func tick() -> void:
	if room == null or not is_instance_valid(room) or nico == null:
		return
	clock += 1
	_noise_rest -= 1
	_gift_rest -= 1
	_hit_t -= 1
	if _hit_t <= 0:
		hits = 0
	for s in _says.duplicate():
		if clock >= int(s[0]):
			_says.erase(s)
			if is_instance_valid(s[1]):
				room.call_out(s[1], str(s[2]), Act4Part.reading(str(s[2])))
	if has("rain"):
		_wet()
	if has("sleepers"):
		var k := _broken_things()
		if k > _broken:
			noise(nico.position.x)
		_broken = k
	if has("big") and not big_done and clock > 90 and not kind.standing().is_empty():
		_make_big(kind.standing()[0])
	_company()
	if has("street") and not _busy():
		_street()

## Nobody is troubled by the street or by a throw while a word waits on his button or a scene runs.
func _busy() -> bool:
	return room.cutscene or not nico.calm.is_empty() or nico.dead

# ---------------------------------------------------------------- rain
func _wet() -> void:
	for a in room.actors:
		if a.state == "knockdown":
			if not a.has_meta("slid"):
				a.set_meta("slid", true)
				a.vel.x *= n("slide", 1.4)
				room.spawn_fx("splash", a.position, 0.0)
		elif a.has_meta("slid"):
			a.remove_meta("slid")
	var p := nico
	if p.state in ["idle", "walk", "run"] and p.move_input.length() < 0.1 and p.control_enabled:
		if _speed.length() > 90.0:
			_slip = _speed
			_slip_t = int(n("skid", 8.0))
		_speed = Vector2.ZERO
		if _slip_t > 0:
			p.position = room.move_actor(p, _slip * Actor.DT * float(_slip_t) / n("skid", 8.0))
			_slip_t -= 1
	else:
		_slip_t = 0
		_speed = p.vel if p.state in ["walk", "run"] else Vector2.ZERO

# ---------------------------------------------------------------- windows: the baby, and the whole street
## [[x, y], ..] of real windows in the houses of this street.
static func panes_of(c: AfterPart, id: String) -> Array:
	return c.own().get("panes", {}).get(id, [])

func _open_panes() -> void:
	var all: Array = panes_of(calls, str(room.room_id)).duplicate()
	if all.is_empty():
		return
	var x: float = float(kind.row.get("x", [nico.position.x + 200.0])[0]) if kind.row.get("x", []) is Array and not kind.row.get("x", []).is_empty() else nico.position.x + 200.0
	all.sort_custom(func(a, b): return absf(a[0] - x) < absf(b[0] - x))
	panes = Panes.new()
	panes.z_index = -13
	for at in all.slice(0, 4 if has("sleepers") else 6):
		panes.list.append({"at": Vector2(at[0], at[1]), "on": has("window"), "head": has("window"), "t": randf() * 9.0})
	if has("sleepers") and not panes.list.any(func(p): return Panes.home(p.at) in Panes.BABIES):      # the baby sleeps in this street, too
		for at in all.slice(4):
			if Panes.home(Vector2(at[0], at[1])) in Panes.BABIES:
				panes.list.append({"at": Vector2(at[0], at[1]), "on": false, "head": false, "t": randf() * 9.0})
	room.add_child(panes)

func noise(near: float) -> void:
	if _noise_rest > 0 or awake or _over or kind.calls.state != "call":
		return
	_noise_rest = 24
	noises += 1
	awake = noises >= int(n("noises", 5.0))
	var at := Vector2(near, 130.0)
	if panes != null and is_instance_valid(panes):
		panes.awake = awake
		var next: Array = panes.list.filter(func(p): return not p.on)
		next.sort_custom(func(a, b): return absf(a.at.x - near) < absf(b.at.x - near))
		var baby: Array = panes.list.filter(func(p): return Panes.home(p.at) in Panes.BABIES)
		if awake:                                     # it cries where it lives, also if its window is lit already
			next = baby + next
		else:                                         # its house is the last to wake
			next = next.filter(func(p): return not p in baby) + next
		if not next.is_empty():
			next[0].on = true
			next[0].head = true
			at = next[0].at
	Audio.sfx("windows_on", -6.0)
	_from_window(at, Act4Part.short("call baby" if awake else "call shh"), 1.6)

## Words out of a window: over it, or below its sill where the picture ends, never before the face. From beyond the picture they come in at
## its edge. A street without windows has a voice in the air.
func _from_window(at: Vector2, words: String, secs: float) -> void:
	if Panes.home(at)[0] == "":
		room.call_from(Vector2(clampf(at.x, room.cam_left() + 60.0, room.cam_right() - 60.0), at.y + 8.0), words, secs)
		return
	room.call_from(Vector2(clampf(at.x, room.cam_left() + 4.0, room.cam_right() - 4.0), at.y - 16.0), words, secs)
	var b: CallBubble = room.bubbles.back()
	b.pane = 34.0
	b._follow()

## The bell of the kind, as it stands now: with the baby awake it is gone.
func care(c: Array) -> Array:
	return [c[0], 0] if awake and c.size() > 1 else c

func _broken_things() -> int:
	return room.props.filter(func(p): return p.broken and not p is AfterThing).size()

## What Nico's blows and throws have done (Room.trick).
func _on_trick(what: String, target: Node, result: String, _floored: bool) -> void:
	if result == "miss" or _over:
		return
	if what in ["thrown_body", "thrown"]:
		noise(target.position.x if target is Node2D else nico.position.x)
	if result == "block" or not target is Enemy:
		return
	hits += 1
	_hit_t = 150
	if has("window") and hits >= int(n("hits", 5.0)) and _gift_rest <= 0 and not _busy():
		_throw_down()

## Somebody up there has something for him: a bun, a broom, two bottles, in turn.
func _throw_down() -> void:
	hits = 0
	_gift_rest = int(n("gift_rest", 600.0))
	var x := clampf(nico.position.x + 46.0 * nico.facing, room.edge_west() + 20.0, room.edge_east() - 20.0)
	var at := Vector2(x, clampf(nico.position.y + 6.0, room.walk_top + 8.0, room.walk_bot - 8.0))
	match _gifts % 3:
		0: room.spawn_heal(maxi(1, int(GameState.max_hp() * n("gift_heal", 0.08))), at)
		1: room.spawn_weapon_pickup("broom", at, 0, 90.0)
		2:
			room.spawn_weapon_pickup("bottle", at, 0, 90.0)
			room.spawn_weapon_pickup("bottle", at + Vector2(18, -8), 0, 80.0)
	var from := Vector2(x, 118.0)
	if panes != null and is_instance_valid(panes) and not panes.list.is_empty():
		var l: Array = panes.list.duplicate()
		l.sort_custom(func(a, b): return absf(a.at.x - x) < absf(b.at.x - x))
		from = l[0].at
		panes.cheer(from)
	_from_window(from, Act4Part.short("call catch %d" % (_gifts % 3 + 1)), 1.8)
	Audio.sfx("throw", -4.0)
	_gifts += 1

# ---------------------------------------------------------------- the one who only came for the ride
func _put_shy() -> void:
	var x: float = nico.position.x + 170.0
	var o := kind.strength()
	o["hat"] = ""
	o["drops"] = []
	shy = room.spawn_enemy(kind.one("B"), room.clamp_ground(Vector2(x, room.walk_top + 10.0)), o)
	shy.hold = true
	shy.xp_reward = 0
	shy.cash_range = [0, 0]
	shy.scripted_anim = "cower"           # both hands before his face
	shy.set_meta("scripted_freeze", true) # he does not think at all, or he would take them down again
	shy.frozen = true
	shy.facing = -1
	shy.set_meta("shy", true)
	shy.damaged.connect(func(_a, _k): _hit_shy())
	_says.append([50, shy, Act4Part.short("call shy")])

func _hit_shy() -> void:
	if shy != null and is_instance_valid(shy):
		var s := _hands_down()
		s.hp = maxi(1, s.hp)
		s.lose_heart(Act4Part.short("call ow"))

func _shy_leaves(at: Vector2) -> void:
	GameState.add_cash(int(n("shy_cash", 20.0)))
	room.float_text(at + Vector2(0, -56), "+$%d" % int(n("shy_cash", 20.0)), UIKit.CASHC)

func _hands_down() -> Enemy:
	var s := shy
	shy = null
	s.scripted_anim = ""
	s.remove_meta("scripted_freeze")
	s.frozen = false
	return s

# ---------------------------------------------------------------- somebody fights along
func _friend_row() -> Dictionary:
	return calls.own().get("friends", {}).get(kind.place(), {})

func _may_come() -> bool:
	return friends.is_empty() and not _friend_row().is_empty() and not str(kind.row.kind) in ["duel", "hat", "odd"] and not _over and not has("tess")

func _whistle_left() -> bool:
	return GameState.has_prize("brass_whistle") and int(calls.book().get("whistle", 0)) <= int(calls.book().get("shows", 0))

func _company() -> void:
	if not friends.is_empty():
		_friend_t -= 1
		_price_whistles()
		if _friend_t <= 0:
			_send_off()
		return
	if not _may_come() or _busy() or kind.standing().is_empty():
		return
	if _along > 0:                       # round the corner with him; he has said what he had to say
		come(_along, false)
	elif has("friend") and not _heat_friend and clock > 80:
		_heat_friend = true
		come(int(n("friend", 2400.0)))
	elif kind.heat >= int(calls.num("heat", "friend_at", 5.0)) and not _heat_friend and clock > int(n("friend_after", 600.0)) and kind.standing().size() >= 2:
		_heat_friend = true
		come(int(n("friend_heat", 1500.0)))
	elif nico.hp > 0 and nico.hp < GameState.max_hp() * n("low", 0.3) and _whistle_left():
		calls.book()["whistle"] = int(calls.book().get("shows", 0)) + 1      # once per show
		Audio.sfx("whistle")
		come(int(n("friend", 2400.0)))

## Somebody of this district walks in from the nearer side and stays so many ticks.
func come(ticks: int, talk: bool = true) -> void:
	_along = 0
	var f := _friend_row()
	var side := -1.0 if nico.position.x < room.cam_x else 1.0
	var x: float = clampf(room.cam_left() - 20.0 if side < 0.0 else room.cam_right() + 20.0, 12.0, room.width - 12.0)
	_friend_t = ticks
	for i in f.ally.size():
		var id := str(f.ally[i])
		var at: Vector2 = room.clamp_ground(Vector2(x, 262.0 + 34.0 * i))
		var a: Actor
		if id == "price":                # she has no fists in the game, she has a whistle
			a = calls.person(room, "price", at, {"mode": "idle"})
			_walk_to_edge(a, side)
		else:
			a = Story.spawn_ally(room, id, at)
		a.facing = int(-side)
		friends.append([a, id])
	var t := clock + 20
	for l in f.get("in", []) if talk else []:
		_says.append([t, _voice(str(l[0])), str(l[2])])
		t += 80
	Audio.sfx("bus_door", -6.0)

func _voice(who: String) -> Actor:
	for f in friends:
		if f[1] == who:
			return f[0]
	return friends[0][0]

func _walk_to_edge(a: Actor, side: float) -> void:
	calls.walk(room, a, room.clamp_ground(Vector2(room.cam_left() + 56.0 if side < 0.0 else room.cam_right() - 56.0, 250.0)), 100.0)

func _price_whistles() -> void:
	for f in friends:
		if f[1] != "price" or not is_instance_valid(f[0]):
			continue
		var every := int(n("whistle_every", 300.0))
		if _friend_t % every == every / 2:
			Audio.sfx("whistle", -3.0)
			for e in kind.standing():
				if absf(e.position.x - f[0].position.x) < n("whistle_near", 200.0) and not e.hold:
					e.hold = true
					e.set_meta("whistled", clock + int(n("whistle_still", 60.0)))
	for e in kind.men:
		if is_instance_valid(e) and e.has_meta("whistled") and clock >= int(e.get_meta("whistled")):
			e.remove_meta("whistled")
			e.hold = false

func _send_off() -> void:
	var gone := friends
	friends = []
	for l in _friend_row().get("out", []):
		for f in gone:
			if (f[1] == str(l[0]) or gone.size() == 1) and is_instance_valid(f[0]):
				room.call_out(f[0], str(l[2]), 2.4)
	for f in gone:
		if is_instance_valid(f[0]):
			_leave(f[0])

func _leave(a: Actor) -> void:
	var r := room
	a.set_meta("scripted_freeze", true)
	a.frozen = true
	a.invuln = 99999
	a.team = Actor.TEAM_NEUTRAL
	var side := -1.0 if a.position.x < r.cam_x else 1.0
	if await calls.wait(r, 0.5) and is_instance_valid(a):
		await calls.walk(r, a, Vector2(clampf(r.cam_left() - 40.0 if side < 0.0 else r.cam_right() + 40.0, -30.0, r.width + 30.0), a.position.y), 130.0)
	if is_instance_valid(a) and is_instance_valid(r) and a.get_parent() != null:
		if a is NPC:
			r.remove_npc(a)
		else:
			r.remove_actor(a)

# ---------------------------------------------------------------- the street does something itself
func _hazard() -> Dictionary:
	return calls.own().get("hazards", {}).get(kind.place(), {})

## Only the streets it is made for; a call that goes on into another one has peace there.
func _here() -> bool:
	return room.room_id in calls.own().twists.street.places.get(kind.place(), [[]])[0]

func _street_begins() -> void:
	if not _here():
		return
	var h := _hazard()
	match str(h.get("do", "")):
		"fish":
			_fish = Fish.new()
			_fish.half = Vector2(h.size[0], h.size[1]) * 0.5
			for s in h.spots:
				_fish.spots.append(room.clamp_ground(Vector2(nico.position.x + 260.0 + float(s[0]), float(s[1]))))
			_fish.z_index = -6
			room.add_child(_fish)
		"tide":
			for m in room.enc.get("machines", []):
				if m.id == "tide":
					_tide = load("res://scripts/act4/tide.gd").put(room, m)

func _warn(v) -> Array:
	var w := kind.warn(v)
	return [w, w]

func _street() -> void:
	if not _here():
		return
	if _fish != null:
		_slide_on_fish()
		return
	var h := _hazard()
	if clock < _next or not h.get("do", "") in ["front", "rings", "gate", "jets"]:
		return
	_next = clock + int(h.get("every", 210))
	match str(h.do):
		"front":
			var dir: float = float(h.sides[_side % h.sides.size()])
			_side += 1
			var m := LaneHazard.strip(room, Rect2(0, h.y[0], room.width, h.y[1] - h.y[0]), {"warn": _warn(h.warn), "act": "launch", "share": float(h.nico),
				"front": float(h.front), "arrow": Vector2(dir, 0), "warn_sfx": str(h.cue), "sfx": "whoosh", "on_catch": _run_over.bind(float(h.foe) - float(h.nico))})
			var c := Rider.new()
			c.look = str(h.look)
			c.mark = m
			c.dir = dir
			room.add_thing(c)
		"rings":
			for q in [Vector2.ZERO, Vector2(-86, 22), Vector2(86, -20)]:
				LaneHazard.ring(room, room.clamp_ground(nico.position + q), Vector2(h.size[0], h.size[1]), {"warn": _warn(h.warn), "act": "hit", "share": float(h.nico),
					"kb": 170.0, "launch": 150.0, "sfx": str(h.cue), "on_catch": _run_over.bind(float(h.foe) - float(h.nico))})
			Audio.sfx("jet_shimmer", -8.0)
		"gate":
			LaneHazard.strip(room, Rect2(h.x[0], room.walk_top, h.x[1] - h.x[0], room.walk_bot - room.walk_top), {"warn": _warn(h.warn), "act": "push", "look": "water",
				"active": int(h.active), "over": 60, "push": Vector2(float(h.push), 0), "arrow": Vector2(1, 0), "jump": 0.0, "warn_sfx": str(h.cue), "sfx": "splash", "on_catch": _wash})
		"jets":
			_jets()

## They are heavier than he is, and it hurts them more: what they lose beyond his share.
func _run_over(a: Actor, more: float) -> void:
	if a is Enemy and not a.ally:
		a.hp = maxi(1, a.hp - int(a.max_hp * more)) if a.hp > 0 else a.hp

func _wash(a: Actor) -> void:
	if a is Enemy and not a.is_boss:
		a.receive_hit(room.hazard_actor, {"power": 0.0, "kb": 60.0, "launch": 90.0, "knockdown": true, "unblockable": true, "hitstun": 20, "sfx": "splash"}, 0.0, 1)

## The rows of the fountain, one after the other, as in the fight on the Plaza.
func _jets() -> void:
	for m in room.enc.get("machines", []):
		if m.id != "jets":
			continue
		var order := range(m.rects.size()).filter(func(i): return i != _row)
		_row = order[randi() % order.size()]
		var q: Array = m.rects[_row]
		_next = clock + int(m.every)
		var h := LaneHazard.strip(room, Rect2(q[0], q[2], q[1] - q[0], q[3] - q[2]), {"warn": _warn([70, 95]), "active": int(m.active), "act": "launch",
			"share": float(m.take), "look": "water", "sfx": str(m.sfx)})
		for y in [264.0, 291.0, 318.0]:
			var s: Node2D = load("res://scripts/act4/velvet_things.gd").Spout.new()
			s.mark = h
			s.xs = [q[0] + 10.0, (q[0] + q[1]) * 0.5, q[1] - 10.0]
			s.position = Vector2(0, y)
			room.world_node.add_child(s)

## Walking is safe. Whoever runs over a mackerel, or falls on one, goes a long way.
func _slide_on_fish() -> void:
	var h := _hazard()
	for a in room.actors:
		if a.z > 2.0 or a.dead or a is NPC:
			continue
		var left := int(a.get_meta("fish", 0))
		if left > 0:
			a.set_meta("fish", left - 1)
			if left > 60:
				a.position = room.move_actor(a, Vector2(float(h.slide) / float(h.over) * float(a.get_meta("fish_dir", 1)), 0))
		elif _fish.holds(a.position) and (a.state == "run" or (a.state == "knockdown" and a.lying)):
			a.set_meta("fish_dir", signf(a.vel.x) if absf(a.vel.x) > 4.0 else float(-a.facing))
			a.set_meta("fish", 60 + int(h.over))
			Audio.sfx("tuna_slap", -7.0)
			room.spawn_fx("splash", a.position, 0.0)
			if a is Enemy and a.state == "run" and not a.is_boss:
				a.receive_hit(room.hazard_actor, {"power": 0.0, "kb": 60.0, "launch": 90.0, "knockdown": true, "unblockable": true, "hitstun": 20, "sfx": "fall"}, 0.0, int(a.get_meta("fish_dir")))

# ---------------------------------------------------------------- it is over
func over(won: bool) -> void:
	if _over:
		return
	_over = true
	if room == null or not is_instance_valid(room):
		return
	room.clear_lane_hazards()
	if won and _shy_home:
		_shy_leaves(nico.position)
	if won and has("sleepers") and not awake and panes != null and is_instance_valid(panes) and not panes.list.is_empty():
		var at: Vector2 = panes.list[0].at
		panes.list[0].on = true
		panes.list[0].head = true
		_from_window(at, Act4Part.short("call father"), 2.0)
	if shy != null and is_instance_valid(shy):
		var s := _hands_down()
		if won:
			_shy_leaves(s.position)
		s.lose_heart(str(calls.own().get("home", [""])[-1]) if won else "")
	if won and has("tess"):
		room.act("tess", "laugh")
	if not friends.is_empty():
		_send_off()

func clear() -> void:
	_over = true
	if room != null and is_instance_valid(room):
		if _tide != null and is_instance_valid(_tide):
			_tide.queue_free()
		if _fish != null and is_instance_valid(_fish):
			_fish.queue_free()
		if panes != null and is_instance_valid(panes):
			panes.queue_free()
		if room.batter != null:
			calls.bat(room, false)
		for f in friends:
			if is_instance_valid(f[0]):
				if f[0] is NPC:
					room.remove_npc(f[0])
				else:
					room.remove_actor(f[0])
	friends = []
	_says = []

# ---------------------------------------------------------------- what is drawn
## Windows that light up in the painted houses, some with a head in them.
## The neighbors at their windows. Every painted window has its own picture, and so the same woman always lives behind the same one
## (tools/scenery/things/panes.py: the order of the windows is that of its frames, four each: looks right, looks left, a habit, hooray).
## The order here never changes. Which of them light up stands in own.panes of calls.json: not the one with the tuba (Brick Row 164) nor
## the two behind the bed sheet (Neon Mile 22 and 58), a lit window would lie over what hangs in front of it.
class Panes extends Node2D:
	const HOMES := {
		"pane_oq_kettle": [Vector2(111, 88), Vector2(137, 88), Vector2(649, 84.5), Vector2(703, 84.5), Vector2(757, 84.5), Vector2(995, 81), Vector2(1065, 81), Vector2(1206, 96.5), Vector2(1372, 93.5), Vector2(1468, 93.5), Vector2(1500, 93.5)],
		"pane_oq_brickrow": [Vector2(26, 108.5), Vector2(164, 108.5), Vector2(450, 108.5), Vector2(824, 98), Vector2(1026, 78.5), Vector2(1124, 78.5), Vector2(1172, 78.5), Vector2(1218, 78.5), Vector2(1264, 84)],
		"pane_cm_gate": [Vector2(54, 87.5), Vector2(166, 87.5), Vector2(569, 82.5), Vector2(640, 82.5), Vector2(682, 84), Vector2(732.5, 84), Vector2(1102, 86), Vector2(1140, 86), Vector2(1318, 86)],
		"pane_nm_marquee": [Vector2(22, 67.5), Vector2(22, 115.5), Vector2(58, 115.5), Vector2(214, 94.5), Vector2(908, 81.9), Vector2(1047, 87.3), Vector2(1197, 87.3), Vector2(1284, 84.85)],
		"pane_up_velvet": [Vector2(86, 95.5), Vector2(166, 95.5), Vector2(308, 105.5), Vector2(456, 95.5), Vector2(600.25, 97.5), Vector2(733.75, 97.5)],
		"pane_up_white": [Vector2(832, 106), Vector2(887, 106), Vector2(932, 106), Vector2(947, 106)],
	}
	const BABIES := [["pane_oq_kettle", 3], ["pane_oq_brickrow", 7], ["pane_cm_gate", 3], ["pane_nm_marquee", 6], ["pane_up_velvet", 5]]
	const WARM := Color(1.0, 0.70, 0.34)
	const BURNS := 0.92                      # how much of the night a lamp behind glass does not mind
	var list: Array = []                     # {at, on, head, t}: a lamp may bring a list of one
	var wide := 1.0                          # the glow, for the narrow windows uptown
	var awake := false                       # the baby
	var dead := false
	var _glow := Node2D.new()
	func _init() -> void:
		_glow.show_behind_parent = true
		_glow.material = RoomVisuals.veil_material()
		_glow.draw.connect(_draw_glow)
		add_child(_glow)
	func tick() -> void:                     # (whoever is a thing of a room is asked every tick)
		pass
	func _process(d: float) -> void:
		for p in list:
			if p.on:
				_live(p, d * 60.0)
		queue_redraw()
		_glow.queue_redraw()
	## Which picture, which window of it: ["", 0] = none is painted at this place.
	static func home(at: Vector2) -> Array:
		for id in HOMES:
			for i in HOMES[id].size():
				if at.distance_squared_to(HOMES[id][i]) < 0.5:
					return [id, i]
		return ["", 0]
	## The color that brings something back which the night has dimmed: `much` = 1 all of it. A picture gets darker with the street's lamps
	## as well (SpriteLib.shade_thing), a glow does not.
	static func over(n: Node, much: float, picture: bool = true) -> Color:
		var c := SpriteLib.daylight if picture else Color.WHITE
		while n is CanvasItem:
			c *= n.modulate
			n = n.get_parent()
		return Color(lerpf(c.r, 1.0, much) / maxf(c.r, 0.1), lerpf(c.g, 1.0, much) / maxf(c.g, 0.1), lerpf(c.b, 1.0, much) / maxf(c.b, 0.1))
	func cheer(from: Vector2, ticks: float = 110.0) -> void:
		for p in list:
			p["joy"] = ticks + minf(absf(p.at.x - from.x) * 0.12, 50.0)
			p["joy_in"] = minf(absf(p.at.x - from.x) * 0.12, 50.0)
	func _live(p: Dictionary, ticks: float) -> void:
		p.t += ticks / 60.0
		p["lit"] = float(p.get("lit", 0.0)) + ticks
		p["joy"] = maxf(float(p.get("joy", 0.0)) - ticks, 0.0)
		p["joy_in"] = maxf(float(p.get("joy_in", 0.0)) - ticks, 0.0)
		p["rest"] = float(p.get("rest", fmod(p.at.x * 0.37, 90.0))) - ticks
		if p.rest > 0.0:
			return
		var r := get_parent()                # somebody turns his head a little later than the street moves on
		var who: Node2D = r.player if r != null and r.get("player") != null else null
		var side := 0 if who == null or who.global_position.x >= p.at.x else 1
		if int(p.get("look", 0)) < 2 and randf() < 0.22 and p.lit > 100.0:
			p["look"] = 2
			p["rest"] = randf_range(55.0, 95.0)
		else:
			p["look"] = side
			p["rest"] = randf_range(35.0, 120.0)
	func _frame(p: Dictionary, i: int, id: String) -> int:
		var look := int(p.get("look", 0))
		if awake and [id, i] in BABIES:
			look = 2
		elif p.get("joy", 0.0) > 0.0 and p.get("joy_in", 0.0) <= 0.0:
			look = 3 if fmod(p.joy, 24.0) > 9.0 else look % 2
		return i * 4 + look
	## The lamp: it catches, goes out again, burns.
	static func burning(p: Dictionary) -> float:
		var t := float(p.get("lit", 99.0))
		if Settings.steady():
			return minf(1.0, t / 40.0)
		return 0.55 if t < 3.0 else 0.0 if t < 6.0 else 0.8 if t < 8.0 else 0.35 if t < 10.0 else minf(1.0, 0.6 + (t - 10.0) / 40.0)
	func _draw_glow() -> void:
		var g := SpriteLib.tex("res://assets/fx2/glow_soft_premul.png")
		if g == null:
			return
		var lift := over(self, BURNS, false)
		for p in list:
			if not p.on:
				continue
			var k := burning(p) * (0.30 + 0.015 * sin(p.t * 5.0 + p.at.x))
			var c := Color(WARM.r * k * lift.r, WARM.g * k * lift.g, WARM.b * k * lift.b, k)
			_glow.draw_texture_rect(g, Rect2(p.at - Vector2(38.0 * wide, 40), Vector2(76.0 * wide, 80)), false, c)
			_glow.draw_texture_rect(g, Rect2(p.at + Vector2(-30.0 * maxf(wide, 0.85), 6), Vector2(60.0 * maxf(wide, 0.85), 74)), false, Color(c.r * 0.6, c.g * 0.6, c.b * 0.6, k * 0.6))
	func _draw() -> void:
		var lift := over(self, BURNS)
		for p in list:
			if not p.on:
				continue
			if not p.has("home"):
				p["home"] = home(p.at)
			var h: Array = p.home
			var k := burning(p)
			if h[0] != "" and SpriteLib.draw_thing(self, h[0], _frame(p, h[1], h[0]), p.at, Color(lift, k)):
				continue
			var r := Rect2(p.at - Vector2(8, 13), Vector2(16, 26))
			draw_rect(r, Color("ffd07a"))
			if p.head:
				var x := sin(p.t * 1.7) * 1.6
				draw_circle(p.at + Vector2(x, 1.0), 3.8, Color("3a2540"), true, -1.0, true)
				draw_rect(Rect2(p.at + Vector2(x - 5.0, 5.0), Vector2(10, 6)), Color("3a2540"))
			draw_line(r.position + Vector2(8, 0), r.position + Vector2(8, 5.0 if p.head else 26.0), Color("5a3a34"), 1.2)
			draw_rect(r, Color("4a2c30"), false, 1.4)

## Three wet places full of mackerel.
class Fish extends Node2D:
	var spots: Array = []
	var half := Vector2(45, 8)
	func holds(p: Vector2) -> bool:
		return spots.any(func(s): return absf(p.x - s.x) <= half.x and absf(p.y - s.y) <= half.y)
	func _draw() -> void:
		var tex := SpriteLib.weapon("fish")
		for i in spots.size():
			var c: Vector2 = spots[i]
			for g in 3:
				draw_set_transform(c, 0.0, Vector2(1.0, half.y / half.x))
				draw_circle(Vector2.ZERO, half.x - 4.0 * g, Color(0.70, 0.88, 0.98, 0.13), true, -1.0, true)
			for k in 7:
				var at := c + Vector2(-34.0 + 11.3 * k, 5.0 * sin(k * 2.4 + i))
				draw_set_transform(at, sin(k * 1.9 + i) * 0.7, Vector2(1.0 if (k + i) % 2 == 0 else -1.0, 1.0))
				if tex:
					var s := 15.0 / maxf(tex.get_width(), 1.0)
					draw_texture_rect(tex, Rect2(-7.5, -tex.get_height() * s * 0.5, 15.0, tex.get_height() * s), false)
				else:
					draw_circle(Vector2.ZERO, 3.0, Color("9fb8c8"))
			draw_set_transform(Vector2.ZERO)

## The bus, the cart or the cab that goes with the front of the mark: its nose is where the node is, the rest is behind it (tools/scenery/things/ride.py).
## When the mark has reached the end of the street, it drives on until nobody sees it any more.
class Rider extends Node2D:
	const Painted := preload("res://scripts/act4/stall_things.gd")
	## Pictures to the right and to the left, how long it is, how far it rolls from one picture of its wheels to the next; then where on it
	## something burns: `lights` [x behind the nose, y, radius, color, strength], and `lit` the panes that have a lamp behind them, [x behind
	## the nose, y, width, height, how far its upper corners lean in, in front and behind, and how strongly]: the night of the street does not make them darker.
	const RIDES := {
		"bus": {"right": "night_bus", "left": "night_bus", "long": 208.0, "step": 12.0, "lights": [[5, -21, 17, "ffe2a0", 0.55], [205, -22, 12, "ff4028", 0.5],
			[60, -61, 46, "ffc860", 0.16], [50, -44, 34, "ffd890", 0.16], [92, -44, 34, "ffd890", 0.16], [134, -44, 34, "ffd890", 0.16], [176, -44, 34, "ffd890", 0.16]],
			"lit": [[46, -51, 26.5, 17.5], [76.5, -51, 26.5, 17.5], [107, -51, 26.5, 17.5], [137.5, -51, 26.5, 17.5], [168, -51, 26.5, 17.5],
				[19.5, -54, 18, 28.5], [4.5, -53.5, 8, 21.5], [17.8, -63.6, 82.5, 9], [3, -25, 3.6, 7.8], [201, -27.5, 2.2, 10.5]]},
		"cart": {"right": "yard_cart", "left": "yard_cart", "long": 69.0, "step": 7.0, "lights": [[66, -28, 13, "ff5030", 0.6], [66, -28, 4, "ffb080", 0.8]], "lit": []},
		"cab": {"right": "night_cab", "left": "night_cab_l", "long": 124.0, "step": 10.0, "lights": [[5, -18, 16, "ffe2a0", 0.55], [122, -19, 11, "ff4028", 0.5],
			[68, -47, 19, "ffd890", 0.3], [58, -32, 24, "ffd890", 0.14]],
			"lit": [[41.2, -36.5, 22, 10.4, 9.6, 0], [66.7, -36.5, 21, 10.4, 0, 4.3], [63, -53.2, 10.8, 11.6, 0.9, 0.9, 0.6], [2.9, -20.1, 3.9, 4.7], [116, -21, 6.3, 5.2]]}}
	var look := "bus"
	var mark: LaneHazard
	var dir := 1.0
	var _room: Node
	var _speed := 0.0
	var _way := 0.0
	var _under: Node2D                 # on the road, below everybody: its shadow, its light, its dust
	var _over: Node2D                  # what burns
	var _dust: Array = []              # [place in the street, drift, age, how long, size, spark]

	func _ready() -> void:
		_room = mark.room
		_speed = mark.front
		_under = Node2D.new()
		_under.z_index = -4
		_under.draw.connect(_draw_under)
		add_child(_under)
		_over = Node2D.new()
		_over.material = RoomVisuals.veil_material()
		_over.draw.connect(_draw_over)
		add_child(_over)

	func tick() -> void:
		if is_instance_valid(mark) and not mark.over_now:
			# The cab keeps to the middle of the mark: on Marquee Strip a car is parked at the lower edge of its lane, and it passes behind that.
			position = Vector2(mark.front_x() - dir * 18.0, mark.position.y + (0.0 if look == "cab" else 6.0))
			visible = mark.t > mark.warn - 30
		else:
			position.x += dir * _speed / 60.0
			var tail: float = position.x - dir * float(RIDES[look].long)
			if not visible or not is_instance_valid(_room) or tail > _room.width + 90.0 or tail < -90.0:
				visible = false
				if get_parent() != null:
					queue_free()
				return
		_way += _speed / 60.0
		_leave()
		queue_redraw()
		_under.queue_redraw()
		_over.queue_redraw()

	## What it leaves behind: dust from its wheels, a puff from its exhaust, sparks under iron on stone.
	func _leave() -> void:
		for d in _dust:
			d[0] += d[1]
			d[2] += 1
			if d[5]:
				d[1].y += 0.09
		_dust = _dust.filter(func(d): return d[2] < d[3])
		if not visible or not Settings.effects_full():
			return
		var n := int(_way / (_speed / 60.0))
		var tail: float = position.x - dir * float(RIDES[look].long)
		if look == "cart":
			for x in ([14.0, 56.0] if n % 2 == 0 else [71.0]):
				_dust.append([Vector2(position.x - dir * x, position.y - 1.0), Vector2(-dir * randf_range(0.2, 1.6), randf_range(-1.5, -0.3)), 0, randi_range(8, 17), 1.0, true])
			if n % 7 == 0:
				_dust.append([Vector2(tail, position.y - 2.0), Vector2(dir * 0.4, -0.08), 0, 34, 9.0, false])
		elif n % 3 == 0:
			_dust.append([Vector2(tail + dir * randf_range(0.0, 8.0), position.y - 3.0), Vector2(dir * randf_range(0.5, 1.2), -0.12), 0, 44, 19.0 if look == "bus" else 14.0, false])
			if n % 12 == 0:
				_dust.append([Vector2(tail, position.y - 9.0), Vector2(dir * 0.9, -0.30), 0, 56, 15.0 if look == "bus" else 10.0, false])

	func _name() -> String:
		return RIDES[look].right if dir > 0.0 else RIDES[look].left

	func _frame() -> int:
		return int(_way / float(RIDES[look].step)) % 3

	## A small sway on its springs; the cart has none, it rattles.
	func _sway() -> Transform2D:
		if look == "cart":
			return Transform2D(sin(_way * 0.17) * 0.006, Vector2(0, -absf(sin(_way * 0.21)) * 0.7))
		return Transform2D(sin(_way * 0.021) * 0.0035, Vector2(0, -sin(_way * 0.035) * 0.45))

	func _draw_under() -> void:
		var soft := SpriteLib.tex("res://assets/fx2/glow_soft.png")
		if soft == null:
			return
		var long: float = RIDES[look].long
		for k in [[0.60, 13.0, 0.60], [0.52, 7.0, 0.55]]:
			_under.draw_texture_rect(soft, Rect2(-dir * long * 0.5 - long * k[0], -4.0 - k[1], long * k[0] * 2.0, k[1] * 2.0), false, Color(0.03, 0.02, 0.08, k[2]))
		for d in _dust:
			if d[5]:
				continue
			var p: float = float(d[2]) / d[3]
			var r: float = d[4] * (0.5 + p)
			_under.draw_texture_rect(soft, Rect2(d[0] - position - Vector2(r, r * 0.7), Vector2(r * 2.0, r * 1.4)), false, Color(0.72, 0.70, 0.80, 0.24 * (1.0 - p) * minf(1.0, p * 6.0)))
		if look != "cart":                      # its light runs ahead of it, wider and weaker
			for k in [[24.0, 34.0, 8.0, 0.60], [62.0, 58.0, 12.0, 0.46], [112.0, 82.0, 16.0, 0.32]]:
				_under.draw_texture_rect(soft, Rect2(dir * k[0] - k[1], -5.0 - k[2], k[1] * 2.0, k[2] * 2.0), false, Color(1.0, 0.90, 0.62, k[3]))

	func _draw_over() -> void:
		var glow := SpriteLib.tex("res://assets/fx2/glow_soft_premul.png")
		var art := SpriteLib.thing(_name())
		if glow == null or art.is_empty():
			return
		_over.draw_set_transform_matrix(_sway())
		var cell: float = _frame() * float(art.w)
		for l in RIDES[look].lit:               # the same panes once more, as light
			var lean := Vector2(l[4], l[5]) if l.size() > 4 else Vector2.ZERO
			var on := PackedVector2Array()
			var uv := PackedVector2Array()
			for q in [Vector2(l[0], l[1] + l[3]), Vector2(l[0] + lean.x, l[1]), Vector2(l[0] + l[2] - lean.y, l[1]), Vector2(l[0] + l[2], l[1] + l[3])]:
				on.append(Vector2(-dir * q.x, q.y))
				uv.append((on[-1] * float(art.den) + Vector2(art.ox + cell, art.oy)) / art.tex.get_size())
			var k: float = l[6] if l.size() > 6 else 1.0
			_over.draw_colored_polygon(on, Color(0.85 * k, 0.72 * k, 0.42 * k, 0.0), uv, art.tex)
		for l in RIDES[look].lights:
			var c := Color(str(l[3]))
			var e: float = l[4]
			_over.draw_texture_rect(glow, Rect2(-dir * l[0] - l[2], l[1] - l[2], l[2] * 2.0, l[2] * 2.0), false, Color(c.r * e, c.g * e, c.b * e, e))
		_over.draw_set_transform(Vector2.ZERO)
		if look != "cart" or not Settings.effects_full():
			return
		var up := 1.0 / clampf(SpriteLib.daylight.r, 0.35, 1.0)     # they burn, whatever the night does to the street
		for x in [14.0, 56.0]:                  # where the iron grinds
			var e: float = up * (0.34 + 0.16 * sin(_way * 0.9 + x))
			_over.draw_texture_rect(glow, Rect2(-dir * x - 8.0, -5.5, 16.0, 9.0), false, Color(e, 0.46 * e, 0.12 * e, 0.0))
		for d in _dust:
			if d[5]:                            # a streak that is hot in front and red behind
				var a: float = up * sqrt(1.0 - float(d[2]) / d[3])
				var at: Vector2 = d[0] - position
				var long: float = maxf(d[1].length() * 3.5, 3.0)
				_over.draw_set_transform(at, d[1].angle())
				_over.draw_texture_rect(glow, Rect2(-long * 1.5, -1.9, long * 2.0, 3.8), false, Color(a, 0.42 * a, 0.10 * a, 0.0))
				_over.draw_texture_rect(glow, Rect2(-long * 0.7, -1.1, long, 2.2), false, Color(a, 0.86 * a, 0.50 * a, 0.0))
		_over.draw_set_transform(Vector2.ZERO)

	func _draw() -> void:
		draw_set_transform_matrix(_sway())
		if Painted.Ink.draw(self, _name(), _frame(), Vector2.ZERO, 0.6):
			return
		draw_set_transform(Vector2.ZERO)
		var s := dir
		var long: float = {"bus": 150.0, "cart": 62.0, "cab": 92.0}[look]
		var tall: float = {"bus": 62.0, "cart": 26.0, "cab": 34.0}[look]
		var body: Color = {"bus": Color("2f6f7a"), "cart": Color("7a4a34"), "cab": Color("e0a02c")}[look]
		var r := Rect2(minf(0.0, -s * long), -tall, long, tall - 7.0)
		if look != "cart":                      # its light runs ahead
			draw_colored_polygon(PackedVector2Array([Vector2(0, -16), Vector2(s * 90.0, -6), Vector2(s * 90.0, 6), Vector2(0, -8)]), Color(1.0, 0.92, 0.66, 0.22))
		draw_rect(r.grow(1.5), Color("1a1226"))
		draw_rect(r, body)
		draw_rect(Rect2(r.position, Vector2(long, 5)), body.lightened(0.25))
		if look == "bus":
			for i in 5:
				draw_rect(Rect2(r.position + Vector2(9.0 + 28.0 * i, 11), Vector2(21, 17)), Color("ffd98a"))
			draw_rect(Rect2(r.position + Vector2(0, 36), Vector2(long, 4)), Color("f1e6cd"))
		elif look == "cab":
			draw_rect(Rect2(r.position + Vector2(20, -11), Vector2(50, 12)), body)
			draw_rect(Rect2(r.position + Vector2(25, -8), Vector2(18, 9)), Color("ffd98a"))
			draw_rect(Rect2(r.position + Vector2(47, -8), Vector2(18, 9)), Color("ffd98a"))
			for i in 8:
				draw_rect(Rect2(r.position + Vector2(4.0 + 11.0 * i, 12), Vector2(5.5, 4)), Color("1a1226"))
		else:
			for i in 5:
				draw_circle(r.position + Vector2(8.0 + 11.5 * i, 0), 7.0, Color("4a4450"), true, -1.0, true)
		for x in [0.18, 0.82]:
			draw_circle(Vector2(r.position.x + long * x, -7), 7.5, Color("1a1226"), true, -1.0, true)
			draw_circle(Vector2(r.position.x + long * x, -7), 3.0, Color("8a8494"), true, -1.0, true)
